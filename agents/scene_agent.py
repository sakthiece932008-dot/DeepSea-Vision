from typing import Optional, Dict, Any, List
from collections import defaultdict
import logging
from agents.base_agent import BaseAgent, AgentMessage

logger = logging.getLogger(__name__)


class SceneUnderstandingAgent(BaseAgent):
    """
    Agent 5: Scene Understanding
    Analyzes scene for anomalies: crowds, suspicious movement, hidden objects, entries/exits.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.crowd_threshold = config.get("crowd_threshold", 10)
        self.anomaly_speed_threshold = config.get("anomaly_speed_threshold", 15.0)
        self.object_history = defaultdict(list)
        self.prev_object_count = defaultdict(int)

    def initialize(self) -> bool:
        """Initialize scene understanding."""
        try:
            self.log_message("info", "Scene understanding agent initialized")
            self.is_running = True
            return True
        except Exception as e:
            self.log_message("error", f"Initialization failed: {str(e)}")
            return False

    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Analyze scene for anomalies."""
        if not self.is_running or message.message_type != "tracked_objects":
            return None

        try:
            tracked_objects = message.payload.get("tracked_objects", [])
            
            # Analyze scene
            anomalies = self._detect_anomalies(tracked_objects)
            object_stats = self._get_object_statistics(tracked_objects)

            return self.create_message(
                message_type="scene_analysis",
                payload={
                    "frame_id": message.payload.get("frame_id"),
                    "frame_bytes": message.payload.get("frame_bytes"),
                    "frame_shape": message.payload.get("frame_shape"),
                    "timestamp": message.payload.get("timestamp"),
                    "fps": message.payload.get("fps"),
                    "tracked_objects": tracked_objects,
                    "anomalies": anomalies,
                    "object_statistics": object_stats,
                },
                metadata=message.metadata,
            )
        except Exception as e:
            self.log_message("error", f"Scene analysis failed: {str(e)}")
            return None

    def _detect_anomalies(self, tracked_objects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect anomalies in the scene."""
        anomalies = []

        # Count objects by class
        class_counts = defaultdict(int)
        high_speed_objects = []
        
        for obj in tracked_objects:
            class_counts[obj["class_name"]] += 1
            
            # Detect rapid movement
            if obj["avg_speed"] > self.anomaly_speed_threshold:
                high_speed_objects.append({
                    "track_id": obj["track_id"],
                    "class_name": obj["class_name"],
                    "speed": obj["avg_speed"],
                    "anomaly_type": "unusual_movement",
                })

        # Crowd detection
        total_count = sum(class_counts.values())
        if total_count > self.crowd_threshold:
            anomalies.append({
                "anomaly_type": "crowd_detected",
                "object_count": total_count,
                "severity": "low" if total_count < 20 else "medium",
                "affected_classes": dict(class_counts),
            })

        # New object detection
        if total_count > self.prev_object_count.get("total", 0):
            new_count = total_count - self.prev_object_count.get("total", 0)
            anomalies.append({
                "anomaly_type": "new_objects_entering",
                "new_object_count": new_count,
                "severity": "info",
            })

        # Object disappearance
        if total_count < self.prev_object_count.get("total", 0):
            disappeared_count = self.prev_object_count.get("total", 0) - total_count
            anomalies.append({
                "anomaly_type": "objects_disappearing",
                "disappeared_count": disappeared_count,
                "severity": "info",
            })

        # High-speed movement
        for obj in high_speed_objects:
            anomalies.append(obj)

        # Update history
        self.prev_object_count["total"] = total_count
        self.prev_object_count.update(class_counts)

        return anomalies

    def _get_object_statistics(self, tracked_objects: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about detected objects."""
        stats = {
            "total_objects": len(tracked_objects),
            "by_class": defaultdict(int),
            "by_risk": defaultdict(int),
            "avg_speed": 0.0,
            "high_confidence_count": 0,
        }

        speeds = []
        for obj in tracked_objects:
            stats["by_class"][obj["class_name"]] += 1
            stats["by_risk"][obj["risk_level"]] += 1
            speeds.append(obj["avg_speed"])
            
            if obj["confidence"] > 0.85:
                stats["high_confidence_count"] += 1

        if speeds:
            stats["avg_speed"] = sum(speeds) / len(speeds)

        # Convert defaultdicts to regular dicts
        stats["by_class"] = dict(stats["by_class"])
        stats["by_risk"] = dict(stats["by_risk"])

        return stats

    def shutdown(self) -> None:
        """Clean up scene understanding resources."""
        self.is_running = False
        self.object_history.clear()
        self.log_message("info", "Scene understanding agent shutdown")

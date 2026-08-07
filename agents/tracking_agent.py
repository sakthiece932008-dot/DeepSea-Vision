import numpy as np
from typing import Optional, Dict, Any, List
from collections import defaultdict
from datetime import datetime
import logging
from agents.base_agent import BaseAgent, AgentMessage

logger = logging.getLogger(__name__)


class TrackedObject:
    """Represents a tracked object with trajectory and metadata."""
    
    next_id = 1
    
    def __init__(self, detection: Dict[str, Any]):
        self.track_id = TrackedObject.next_id
        TrackedObject.next_id += 1
        self.class_name = detection["class_name"]
        self.risk_level = detection["risk_level"]
        self.detections = [detection]
        self.created_at = datetime.utcnow()
        self.last_seen = datetime.utcnow()
        self.trajectory = [detection["center"]]
        self.speeds = []
        self.last_center = detection["center"]

    def update(self, detection: Dict[str, Any]) -> None:
        """Update track with new detection."""
        center = detection["center"]
        
        # Calculate speed (pixels per frame)
        dx = center[0] - self.last_center[0]
        dy = center[1] - self.last_center[1]
        speed = np.sqrt(dx**2 + dy**2)
        self.speeds.append(speed)
        
        # Keep last 30 speeds for averaging
        if len(self.speeds) > 30:
            self.speeds.pop(0)
        
        self.detections.append(detection)
        self.trajectory.append(center)
        self.last_center = center
        self.last_seen = datetime.utcnow()
    
    def get_avg_speed(self) -> float:
        """Get average speed over last detections."""
        return np.mean(self.speeds) if self.speeds else 0.0
    
    def get_direction(self) -> Optional[str]:
        """Estimate direction of movement."""
        if len(self.trajectory) < 2:
            return None
        
        last = self.trajectory[-1]
        prev = self.trajectory[-2]
        dx = last[0] - prev[0]
        dy = last[1] - prev[1]
        
        if abs(dx) < 1 and abs(dy) < 1:
            return "stationary"
        
        angle = np.degrees(np.arctan2(dy, dx))
        
        if -22.5 <= angle < 22.5:
            return "right"
        elif 22.5 <= angle < 67.5:
            return "down-right"
        elif 67.5 <= angle < 112.5:
            return "down"
        elif 112.5 <= angle < 157.5:
            return "down-left"
        elif 157.5 <= angle or angle < -157.5:
            return "left"
        elif -157.5 <= angle < -112.5:
            return "up-left"
        elif -112.5 <= angle < -67.5:
            return "up"
        else:
            return "up-right"


class TrackingAgent(BaseAgent):
    """
    Agent 4: Multi-Object Tracking
    Tracks objects across frames: trajectory, speed, direction.
    Uses simple centroid distance + confidence-based association.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.max_distance = config.get("max_tracking_distance", 50)
        self.max_age = config.get("max_age_frames", 30)
        self.tracked_objects: Dict[int, TrackedObject] = {}
        self.frame_count = 0

    def initialize(self) -> bool:
        """Initialize tracking."""
        try:
            self.log_message("info", "Tracking agent initialized")
            self.is_running = True
            return True
        except Exception as e:
            self.log_message("error", f"Initialization failed: {str(e)}")
            return False

    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Track detections across frames."""
        if not self.is_running or message.message_type != "detections":
            return None

        try:
            detections = message.payload.get("detections", [])
            self.frame_count += 1

            # Update tracks
            tracked = self._update_tracks(detections)

            # Remove expired tracks
            self._prune_tracks()

            return self.create_message(
                message_type="tracked_objects",
                payload={
                    "frame_id": message.payload.get("frame_id"),
                    "frame_bytes": message.payload.get("frame_bytes"),
                    "frame_shape": message.payload.get("frame_shape"),
                    "timestamp": message.payload.get("timestamp"),
                    "fps": message.payload.get("fps"),
                    "detections": detections,
                    "tracked_objects": tracked,
                    "total_objects": len(self.tracked_objects),
                },
                metadata=message.metadata,
            )
        except Exception as e:
            self.log_message("error", f"Tracking failed: {str(e)}")
            return None

    def _update_tracks(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Match detections to existing tracks and create new tracks."""
        matched = set()
        tracked_list = []

        for detection in detections:
            best_track_id = None
            best_distance = self.max_distance

            # Find closest track
            for track_id, track in self.tracked_objects.items():
                if track_id in matched:
                    continue

                dist = self._bbox_distance(
                    detection["center"], track.last_center
                )

                if dist < best_distance:
                    best_distance = dist
                    best_track_id = track_id

            # Update existing track or create new one
            if best_track_id is not None:
                self.tracked_objects[best_track_id].update(detection)
                matched.add(best_track_id)
            else:
                # Create new track
                track = TrackedObject(detection)
                self.tracked_objects[track.track_id] = track
                best_track_id = track.track_id

            # Build output
            track = self.tracked_objects[best_track_id]
            tracked_list.append({
                "track_id": best_track_id,
                "class_name": track.class_name,
                "risk_level": track.risk_level,
                "bbox": detection["bbox"],
                "confidence": detection["confidence"],
                "avg_speed": track.get_avg_speed(),
                "direction": track.get_direction(),
                "trajectory_length": len(track.trajectory),
                "age_frames": len(track.detections),
            })

        return tracked_list

    def _bbox_distance(self, center1: List[float], center2: List[float]) -> float:
        """Calculate Euclidean distance between centers."""
        return np.sqrt((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)

    def _prune_tracks(self) -> None:
        """Remove tracks that haven't been updated."""
        to_remove = []
        for track_id, track in self.tracked_objects.items():
            age = self.frame_count - len(track.detections)
            if age > self.max_age:
                to_remove.append(track_id)

        for track_id in to_remove:
            del self.tracked_objects[track_id]

    def shutdown(self) -> None:
        """Clean up tracking resources."""
        self.is_running = False
        self.tracked_objects.clear()
        self.log_message("info", "Tracking agent shutdown")

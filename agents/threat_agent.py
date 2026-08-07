from typing import Optional, Dict, Any, List
from enum import Enum
import logging
from agents.base_agent import BaseAgent, AgentMessage

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk classification levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ThreatAssessmentAgent(BaseAgent):
    """
    Agent 6: Threat Assessment
    Assigns risk scores based on configurable thresholds:
    - Low: Fish, coral, rocks (<60% confidence)
    - Medium: Unknown objects, unusual movement (60–89% confidence)
    - High: Hazards with high confidence (≥90%)
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.alert_low_threshold = config.get("alert_low_threshold", 0.60)
        self.alert_medium_threshold = config.get("alert_medium_threshold", 0.89)
        self.alert_high_threshold = config.get("alert_high_threshold", 0.90)
        self.unknown_object_alert_threshold = config.get("unknown_object_alert_threshold", 0.70)
        
        # High-risk object classes
        self.high_risk_classes = {"mine", "torpedo"}
        self.medium_risk_classes = {"underwater_vehicle", "unknown"}
        
        self.alert_history = []
        self.max_history = 100

    def initialize(self) -> bool:
        """Initialize threat assessment."""
        try:
            self.log_message("info", f"Threat assessment agent initialized")
            self.log_message("info", f"Thresholds - Low: {self.alert_low_threshold}, Medium: {self.alert_medium_threshold}, High: {self.alert_high_threshold}")
            self.is_running = True
            return True
        except Exception as e:
            self.log_message("error", f"Initialization failed: {str(e)}")
            return False

    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Assess threat level and generate alerts."""
        if not self.is_running or message.message_type != "scene_analysis":
            return None

        try:
            tracked_objects = message.payload.get("tracked_objects", [])
            anomalies = message.payload.get("anomalies", [])
            
            # Assess threats
            alerts = self._generate_alerts(tracked_objects, anomalies)
            threat_level = self._calculate_overall_threat(tracked_objects, anomalies)

            return self.create_message(
                message_type="threat_assessment",
                payload={
                    "frame_id": message.payload.get("frame_id"),
                    "frame_bytes": message.payload.get("frame_bytes"),
                    "frame_shape": message.payload.get("frame_shape"),
                    "timestamp": message.payload.get("timestamp"),
                    "fps": message.payload.get("fps"),
                    "tracked_objects": tracked_objects,
                    "alerts": alerts,
                    "threat_level": threat_level,
                    "alert_count": len(alerts),
                },
                metadata=message.metadata,
            )
        except Exception as e:
            self.log_message("error", f"Threat assessment failed: {str(e)}")
            return None

    def _generate_alerts(self, tracked_objects: List[Dict[str, Any]], anomalies: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate alerts for detected threats."""
        alerts = []

        # Assess each tracked object
        for obj in tracked_objects:
            risk_score = self._assess_object_risk(obj)
            
            if risk_score["level"] == RiskLevel.HIGH:
                alert = {
                    "alert_type": "high_risk",
                    "track_id": obj["track_id"],
                    "class_name": obj["class_name"],
                    "confidence": obj["confidence"],
                    "risk_score": risk_score["score"],
                    "reason": risk_score["reason"],
                    "severity": "critical",
                    "requires_action": True,
                }
                alerts.append(alert)
                self.alert_history.append(alert)
                
            elif risk_score["level"] == RiskLevel.MEDIUM:
                alert = {
                    "alert_type": "medium_risk",
                    "track_id": obj["track_id"],
                    "class_name": obj["class_name"],
                    "confidence": obj["confidence"],
                    "risk_score": risk_score["score"],
                    "reason": risk_score["reason"],
                    "severity": "warning",
                    "requires_action": False,
                }
                alerts.append(alert)
                self.alert_history.append(alert)

        # Assess anomalies
        for anomaly in anomalies:
            if anomaly.get("anomaly_type") in ["unusual_movement", "crowd_detected"]:
                if anomaly.get("severity") == "medium":
                    alerts.append({
                        "alert_type": "anomaly_warning",
                        "anomaly_type": anomaly["anomaly_type"],
                        "severity": "warning",
                        "requires_action": False,
                    })

        # Trim history
        if len(self.alert_history) > self.max_history:
            self.alert_history = self.alert_history[-self.max_history:]

        return alerts

    def _assess_object_risk(self, obj: Dict[str, Any]) -> Dict[str, Any]:
        """Assess risk level of a single object."""
        class_name = obj["class_name"]
        confidence = obj["confidence"]
        
        # High-risk objects with high confidence
        if class_name in self.high_risk_classes and confidence >= self.alert_high_threshold:
            return {
                "level": RiskLevel.HIGH,
                "score": 1.0,
                "reason": f"{class_name} detected with {confidence:.2%} confidence",
            }
        
        # Unknown objects with sufficient confidence
        if class_name == "unknown" and confidence >= self.unknown_object_alert_threshold:
            return {
                "level": RiskLevel.MEDIUM,
                "score": 0.7,
                "reason": f"Unknown object with {confidence:.2%} confidence",
            }
        
        # Medium-risk objects with high confidence
        if class_name in self.medium_risk_classes and confidence >= self.alert_medium_threshold:
            return {
                "level": RiskLevel.MEDIUM,
                "score": 0.6,
                "reason": f"{class_name} detected with {confidence:.2%} confidence",
            }
        
        # Generic risk based on confidence
        if confidence >= self.alert_high_threshold:
            return {
                "level": RiskLevel.MEDIUM,
                "score": 0.5,
                "reason": f"High-confidence {class_name} detection",
            }
        
        return {
            "level": RiskLevel.LOW,
            "score": 0.0,
            "reason": f"Low-risk {class_name}",
        }

    def _calculate_overall_threat(self, tracked_objects: List[Dict[str, Any]], anomalies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall threat level for the scene."""
        high_count = 0
        medium_count = 0
        
        for obj in tracked_objects:
            risk = self._assess_object_risk(obj)
            if risk["level"] == RiskLevel.HIGH:
                high_count += 1
            elif risk["level"] == RiskLevel.MEDIUM:
                medium_count += 1
        
        # Determine overall threat
        if high_count > 0:
            return {
                "level": "high",
                "status": "CRITICAL",
                "description": f"{high_count} high-risk object(s) detected",
            }
        elif medium_count > 0:
            return {
                "level": "medium",
                "status": "WARNING",
                "description": f"{medium_count} medium-risk object(s) detected",
            }
        else:
            return {
                "level": "low",
                "status": "NORMAL",
                "description": "No threats detected",
            }

    def shutdown(self) -> None:
        """Clean up threat assessment resources."""
        self.is_running = False
        self.alert_history.clear()
        self.log_message("info", "Threat assessment agent shutdown")

import cv2
import numpy as np
from typing import Optional, Dict, Any, List, Tuple
import logging
from agents.base_agent import BaseAgent, AgentMessage

logger = logging.getLogger(__name__)

try:
    from ultralytics import YOLO
except ImportError:
    logger.warning("ultralytics not installed. Detection will be disabled.")


class ObjectDetectionAgent(BaseAgent):
    """
    Agent 3: Object Detection
    Detects underwater objects: fish, coral, rocks, vehicles, mines, torpedoes, pipelines, unknowns.
    Uses YOLO (ONNX) for CPU-efficient inference.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.model_name = config.get("model_detection", "yolov11n")
        self.confidence_threshold = config.get("confidence_threshold", 0.5)
        self.nms_threshold = config.get("nms_threshold", 0.45)
        self.model = None
        
        # Class mapping for underwater objects
        self.class_names = {
            0: "fish",
            1: "coral",
            2: "rock",
            3: "underwater_vehicle",
            4: "mine",
            5: "torpedo",
            6: "pipeline",
            7: "unknown",
        }
        
        # Risk classification
        self.risk_map = {
            "fish": "low",
            "coral": "low",
            "rock": "low",
            "underwater_vehicle": "medium",
            "mine": "high",
            "torpedo": "high",
            "pipeline": "low",
            "unknown": "medium",
        }

    def initialize(self) -> bool:
        """Load YOLO model."""
        try:
            self.model = YOLO(f"{self.model_name}.pt")
            self.log_message("info", f"YOLO model {self.model_name} loaded")
            self.is_running = True
            return True
        except Exception as e:
            self.log_message("error", f"Model loading failed: {str(e)}")
            return False

    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Detect objects in frame."""
        if not self.is_running or self.model is None:
            return message  # Pass through if model unavailable

        if message.message_type not in ["frame", "enhanced_frame"]:
            return None

        try:
            # Decode frame
            frame_bytes = message.payload.get("frame_bytes")
            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if frame is None:
                return None

            # Run detection
            results = self.model(frame, conf=self.confidence_threshold, verbose=False)
            
            detections = self._parse_detections(results[0])

            return self.create_message(
                message_type="detections",
                payload={
                    "frame_id": message.payload.get("frame_id"),
                    "frame_bytes": frame_bytes,
                    "frame_shape": frame.shape,
                    "timestamp": message.payload.get("timestamp"),
                    "fps": message.payload.get("fps"),
                    "detections": detections,
                    "detection_count": len(detections),
                },
                metadata={
                    "model": self.model_name,
                    "confidence_threshold": self.confidence_threshold,
                    **message.metadata,
                },
            )
        except Exception as e:
            self.log_message("error", f"Detection failed: {str(e)}")
            return message

    def _parse_detections(self, result) -> List[Dict[str, Any]]:
        """Parse YOLO detections into standard format."""
        detections = []
        
        if result.boxes is None or len(result.boxes) == 0:
            return detections

        for box in result.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            confidence = box.conf[0].item()
            class_id = int(box.cls[0].item())
            
            class_name = self.class_names.get(class_id, "unknown")
            risk_level = self.risk_map.get(class_name, "low")

            detection = {
                "bbox": [x1, y1, x2, y2],
                "confidence": confidence,
                "class_id": class_id,
                "class_name": class_name,
                "risk_level": risk_level,
                "width": x2 - x1,
                "height": y2 - y1,
                "center": [(x1 + x2) / 2, (y1 + y2) / 2],
            }
            detections.append(detection)

        return sorted(detections, key=lambda x: x["confidence"], reverse=True)

    def shutdown(self) -> None:
        """Clean up detection resources."""
        self.is_running = False
        self.model = None
        self.log_message("info", "Detection agent shutdown")

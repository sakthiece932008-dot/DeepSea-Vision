import cv2
import time
import numpy as np
from typing import Optional, Dict, Any
from datetime import datetime
from agents.base_agent import BaseAgent, AgentMessage
import logging

logger = logging.getLogger(__name__)


class DataAcquisitionAgent(BaseAgent):
    """
    Agent 1: Data Acquisition
    Captures live frames from USB camera, applies timestamping and FPS tracking.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.camera = None
        self.camera_id = config.get("camera_device_id", 0)
        self.width = config.get("camera_width", 1280)
        self.height = config.get("camera_height", 720)
        self.target_fps = config.get("camera_fps", 30)
        self.frame_count = 0
        self.fps = 0
        self.last_time = time.time()
        self.frame_interval = 1.0 / self.target_fps

    def initialize(self) -> bool:
        """Initialize USB camera."""
        try:
            self.camera = cv2.VideoCapture(self.camera_id)
            if not self.camera.isOpened():
                self.log_message("error", f"Failed to open camera {self.camera_id}")
                return False

            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.camera.set(cv2.CAP_PROP_FPS, self.target_fps)

            self.is_running = True
            self.log_message("info", f"Camera initialized: {self.width}x{self.height} @ {self.target_fps} FPS")
            return True
        except Exception as e:
            self.log_message("error", f"Initialization failed: {str(e)}")
            return False

    def process(self, message: Optional[AgentMessage] = None) -> Optional[AgentMessage]:
        """Capture next frame from camera."""
        if not self.is_running or self.camera is None:
            return None

        ret, frame = self.camera.read()
        if not ret or frame is None:
            self.log_message("warning", "Failed to read frame from camera")
            return None

        # Resize if necessary
        if frame.shape[1] != self.width or frame.shape[0] != self.height:
            frame = cv2.resize(frame, (self.width, self.height))

        # Update FPS counter
        self.frame_count += 1
        current_time = time.time()
        elapsed = current_time - self.last_time
        if elapsed >= 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.last_time = current_time

        # Create message with frame data
        frame_bytes = cv2.imencode('.jpg', frame)[1].tobytes()
        
        return self.create_message(
            message_type="frame",
            payload={
                "frame_id": self.frame_count,
                "frame_bytes": frame_bytes,
                "frame_shape": frame.shape,
                "timestamp": datetime.utcnow().isoformat(),
                "fps": self.fps,
            },
            metadata={
                "camera_id": self.camera_id,
                "resolution": f"{self.width}x{self.height}",
                "source": "usb_camera",
            },
        )

    def shutdown(self) -> None:
        """Release camera resources."""
        if self.camera:
            self.camera.release()
            self.is_running = False
            self.log_message("info", "Camera released")

    def get_camera_status(self) -> Dict[str, Any]:
        """Get current camera status."""
        return {
            "is_open": self.camera.isOpened() if self.camera else False,
            "fps": self.fps,
            "resolution": f"{self.width}x{self.height}",
            "frame_count": self.frame_count,
        }

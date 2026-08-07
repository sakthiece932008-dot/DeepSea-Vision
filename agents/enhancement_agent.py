import cv2
import numpy as np
from typing import Optional, Dict, Any
import logging
from agents.base_agent import BaseAgent, AgentMessage

logger = logging.getLogger(__name__)


class ImageEnhancementAgent(BaseAgent):
    """
    Agent 2: Image Enhancement
    Enhances underwater images: low-light, blur, color correction, dehazing, noise removal.
    Uses lightweight OpenCV-based techniques for CPU-only inference.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, config)
        self.enable_clahe = config.get("enable_clahe", True)
        self.enable_denoise = config.get("enable_denoise", True)
        self.enable_unsharp = config.get("enable_unsharp_mask", True)
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def initialize(self) -> bool:
        """Initialize enhancement parameters."""
        try:
            self.log_message("info", "Enhancement agent initialized")
            self.is_running = True
            return True
        except Exception as e:
            self.log_message("error", f"Initialization failed: {str(e)}")
            return False

    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Enhance incoming frame."""
        if not self.is_running or message.message_type != "frame":
            return None

        try:
            # Decode frame from bytes
            frame_bytes = message.payload.get("frame_bytes")
            if not frame_bytes:
                return None

            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if frame is None:
                self.log_message("warning", "Failed to decode frame")
                return None

            # Apply enhancements
            enhanced = self._enhance_frame(frame)

            # Encode enhanced frame
            enhanced_bytes = cv2.imencode('.jpg', enhanced)[1].tobytes()

            return self.create_message(
                message_type="enhanced_frame",
                payload={
                    "frame_id": message.payload.get("frame_id"),
                    "frame_bytes": enhanced_bytes,
                    "frame_shape": enhanced.shape,
                    "timestamp": message.payload.get("timestamp"),
                    "fps": message.payload.get("fps"),
                    "enhancements_applied": [
                        "CLAHE" if self.enable_clahe else None,
                        "denoise" if self.enable_denoise else None,
                        "unsharp_mask" if self.enable_unsharp else None,
                    ],
                },
                metadata=message.metadata,
            )
        except Exception as e:
            self.log_message("error", f"Enhancement failed: {str(e)}")
            return None

    def _enhance_frame(self, frame: np.ndarray) -> np.ndarray:
        """Apply enhancement pipeline to frame."""
        enhanced = frame.copy()

        # Denoise (reduces noise, improves detection)
        if self.enable_denoise:
            enhanced = cv2.fastNlMeansDenoisingColored(
                enhanced, h=10, hForColorComponents=10, templateWindowSize=7, searchWindowSize=21
            )

        # CLAHE for contrast enhancement (improves visibility in low-light)
        if self.enable_clahe:
            lab = cv2.cvtColor(enhanced, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            l = self.clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

        # Unsharp masking (sharpens edges, improves object definition)
        if self.enable_unsharp:
            gaussian = cv2.GaussianBlur(enhanced, (0, 0), 2.0)
            enhanced = cv2.addWeighted(enhanced, 1.5, gaussian, -0.5, 0)

        # Normalize intensity
        enhanced = cv2.normalize(enhanced, None, 0, 255, cv2.NORM_MINMAX)

        return np.uint8(enhanced)

    def shutdown(self) -> None:
        """Clean up enhancement resources."""
        self.is_running = False
        self.log_message("info", "Enhancement agent shutdown")

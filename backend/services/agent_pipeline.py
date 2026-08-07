import asyncio
import logging
from typing import Dict, Any, Optional
from agents import (
    DataAcquisitionAgent,
    ImageEnhancementAgent,
    ObjectDetectionAgent,
    TrackingAgent,
    SceneUnderstandingAgent,
    ThreatAssessmentAgent,
    AgentMessage,
)

logger = logging.getLogger(__name__)


class AgentPipeline:
    """
    Orchestrates the multi-agentic pipeline:
    Acquisition → Enhancement → Detection → Tracking → Scene → Threat → Dashboard
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.is_running = False
        
        # Initialize agents
        self.acquisition_agent = DataAcquisitionAgent("acquisition", config)
        self.enhancement_agent = ImageEnhancementAgent("enhancement", config)
        self.detection_agent = ObjectDetectionAgent("detection", config)
        self.tracking_agent = TrackingAgent("tracking", config)
        self.scene_agent = SceneUnderstandingAgent("scene", config)
        self.threat_agent = ThreatAssessmentAgent("threat", config)
        
        self.agents = [
            self.acquisition_agent,
            self.enhancement_agent,
            self.detection_agent,
            self.tracking_agent,
            self.scene_agent,
            self.threat_agent,
        ]

    def initialize(self) -> bool:
        """Initialize all agents."""
        try:
            for agent in self.agents:
                if not agent.initialize():
                    logger.error(f"Failed to initialize {agent.agent_id}")
                    return False
            
            logger.info("All agents initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Pipeline initialization failed: {str(e)}")
            return False

    async def run(self) -> None:
        """Main pipeline loop."""
        self.is_running = True
        frame_count = 0
        
        try:
            while self.is_running:
                # Acquisition
                message = self.acquisition_agent.process()
                if message is None:
                    await asyncio.sleep(0.01)
                    continue
                
                # Enhancement
                message = self.enhancement_agent.process(message)
                if message is None:
                    continue
                
                # Detection
                message = self.detection_agent.process(message)
                if message is None:
                    continue
                
                # Tracking
                message = self.tracking_agent.process(message)
                if message is None:
                    continue
                
                # Scene Understanding
                message = self.scene_agent.process(message)
                if message is None:
                    continue
                
                # Threat Assessment
                message = self.threat_agent.process(message)
                if message is None:
                    continue
                
                # Frame processed - emit to websocket
                await self._broadcast_frame(message)
                
                frame_count += 1
                
                # Small delay to prevent busy-waiting
                await asyncio.sleep(0.001)
                
        except Exception as e:
            logger.error(f"Pipeline error: {str(e)}")
            self.is_running = False

    async def _broadcast_frame(self, message: AgentMessage) -> None:
        """Broadcast processed frame to connected clients."""
        try:
            from backend.websocket import manager
            
            # Extract relevant data for dashboard
            frame_data = {
                "frame_id": message.payload.get("frame_id"),
                "timestamp": message.payload.get("timestamp"),
                "fps": message.payload.get("fps"),
                "tracked_objects": message.payload.get("tracked_objects", []),
                "alerts": message.payload.get("alerts", []),
                "threat_level": message.payload.get("threat_level", {}),
            }
            
            # Send to all connected clients
            await manager.broadcast_frame(frame_data)
        except Exception as e:
            logger.error(f"Failed to broadcast frame: {str(e)}")

    def shutdown(self) -> None:
        """Shutdown all agents."""
        self.is_running = False
        for agent in self.agents:
            agent.shutdown()
        logger.info("All agents shut down")

    def get_status(self) -> Dict[str, Any]:
        """Get pipeline status."""
        return {
            "is_running": self.is_running,
            "agents": {
                "acquisition": self.acquisition_agent.get_camera_status()
                if hasattr(self.acquisition_agent, "get_camera_status")
                else None,
                "threat_level": self.threat_agent.alert_history[-1]
                if self.threat_agent.alert_history
                else None,
            },
        }

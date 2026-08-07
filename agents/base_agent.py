import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class AgentMessage:
    """Standard message format for inter-agent communication."""
    agent_id: str
    timestamp: datetime
    message_type: str  # e.g., "frame", "detection", "tracking", "alert"
    payload: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None


class BaseAgent(ABC):
    """Base class for all underwater surveillance agents."""

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        self.agent_id = agent_id
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self.is_running = False

    @abstractmethod
    def initialize(self) -> bool:
        """Initialize agent resources (models, connections, etc.)."""
        pass

    @abstractmethod
    def process(self, message: AgentMessage) -> Optional[AgentMessage]:
        """Process incoming message and return output message."""
        pass

    @abstractmethod
    def shutdown(self) -> None:
        """Clean up agent resources."""
        pass

    def log_message(self, level: str, msg: str) -> None:
        """Log agent activity."""
        getattr(self.logger, level.lower())(f"[{self.agent_id}] {msg}")

    def create_message(
        self,
        message_type: str,
        payload: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AgentMessage:
        """Create an outgoing message."""
        return AgentMessage(
            agent_id=self.agent_id,
            timestamp=datetime.utcnow(),
            message_type=message_type,
            payload=payload,
            metadata=metadata or {},
        )

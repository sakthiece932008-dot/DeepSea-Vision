import asyncio
import logging
import json
from typing import Dict, Any, List, Set
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time dashboard updates."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        """Register a new WebSocket connection."""
        await websocket.accept()
        async with self.lock:
            self.active_connections.add(websocket)
        logger.info(f"Client connected. Total clients: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        async with self.lock:
            self.active_connections.discard(websocket)
        logger.info(f"Client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast_frame(self, frame_data: Dict[str, Any]):
        """Broadcast frame data to all connected clients."""
        if not self.active_connections:
            return

        message = json.dumps({
            "type": "frame_update",
            "data": frame_data,
        })

        disconnected = []
        async with self.lock:
            for connection in self.active_connections:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"Failed to send message: {str(e)}")
                    disconnected.append(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            await self.disconnect(connection)

    async def broadcast_alert(self, alert: Dict[str, Any]):
        """Broadcast alert to all connected clients."""
        if not self.active_connections:
            return

        message = json.dumps({
            "type": "alert",
            "data": alert,
        })

        disconnected = []
        async with self.lock:
            for connection in self.active_connections:
                try:
                    await connection.send_text(message)
                except Exception as e:
                    logger.error(f"Failed to send alert: {str(e)}")
                    disconnected.append(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            await self.disconnect(connection)

    async def close_all(self):
        """Close all connections."""
        async with self.lock:
            for connection in self.active_connections:
                try:
                    await connection.close()
                except Exception as e:
                    logger.error(f"Error closing connection: {str(e)}")
            self.active_connections.clear()


# Global manager instance
manager = ConnectionManager()

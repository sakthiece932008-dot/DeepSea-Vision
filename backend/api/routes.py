from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from typing import Dict, Any
import logging
from backend.websocket import manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/status")
async def get_status() -> Dict[str, Any]:
    """Get pipeline status."""
    try:
        from backend.main import agent_pipeline
        
        if agent_pipeline is None:
            return {"status": "not_initialized"}
        
        return agent_pipeline.get_status()
    except Exception as e:
        logger.error(f"Status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/camera-status")
async def get_camera_status() -> Dict[str, Any]:
    """Get camera status."""
    try:
        from backend.main import agent_pipeline
        
        if agent_pipeline is None or agent_pipeline.acquisition_agent is None:
            return {"status": "unavailable"}
        
        return agent_pipeline.acquisition_agent.get_camera_status()
    except Exception as e:
        logger.error(f"Camera status check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alert-history")
async def get_alert_history(limit: int = 50) -> Dict[str, Any]:
    """Get recent alerts."""
    try:
        from backend.main import agent_pipeline
        
        if agent_pipeline is None or agent_pipeline.threat_agent is None:
            return {"alerts": []}
        
        alerts = agent_pipeline.threat_agent.alert_history[-limit:]
        return {
            "alerts": alerts,
            "total": len(alerts),
        }
    except Exception as e:
        logger.error(f"Alert history retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for live dashboard updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            logger.debug(f"Received: {data}")
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
        logger.info("Client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await manager.disconnect(websocket)

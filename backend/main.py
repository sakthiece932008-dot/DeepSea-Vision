import logging
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import dotenv
import os

# Load environment variables
dotenv.load_dotenv(os.path.join(os.path.dirname(__file__), "..", "configs", ".env"))

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Import after env setup
from backend.services.agent_pipeline import AgentPipeline
from backend.api import routes
from backend.websocket import manager


# Global agent pipeline
agent_pipeline = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle: startup and shutdown."""
    global agent_pipeline
    
    # Startup
    logger.info("Starting DeepSea Vision Backend")
    
    config = {
        "camera_device_id": int(os.getenv("CAMERA_DEVICE_ID", 0)),
        "camera_width": int(os.getenv("CAMERA_WIDTH", 1280)),
        "camera_height": int(os.getenv("CAMERA_HEIGHT", 720)),
        "camera_fps": int(os.getenv("CAMERA_FPS", 30)),
        "model_detection": os.getenv("MODEL_DETECTION", "yolov11n"),
        "confidence_threshold": float(os.getenv("CONFIDENCE_THRESHOLD", 0.5)),
        "nms_threshold": float(os.getenv("NMS_THRESHOLD", 0.45)),
        "alert_low_threshold": float(os.getenv("ALERT_LOW_THRESHOLD", 0.60)),
        "alert_medium_threshold": float(os.getenv("ALERT_MEDIUM_THRESHOLD", 0.89)),
        "alert_high_threshold": float(os.getenv("ALERT_HIGH_THRESHOLD", 0.90)),
        "unknown_object_alert_threshold": float(os.getenv("UNKNOWN_OBJECT_ALERT_THRESHOLD", 0.70)),
    }
    
    agent_pipeline = AgentPipeline(config)
    if agent_pipeline.initialize():
        logger.info("Agent pipeline initialized")
        # Start agent loop in background
        asyncio.create_task(agent_pipeline.run())
    else:
        logger.error("Failed to initialize agent pipeline")
    
    yield
    
    # Shutdown
    logger.info("Shutting down DeepSea Vision Backend")
    if agent_pipeline:
        agent_pipeline.shutdown()
    await manager.close_all()


# Create FastAPI app
app = FastAPI(
    title="DeepSea Vision API",
    description="Underwater AI Surveillance System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(routes.router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "pipeline": "running" if agent_pipeline and agent_pipeline.is_running else "stopped",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000)),
    )

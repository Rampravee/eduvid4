"""
Main FastAPI application for Educational Animation Video Generator.

This is the entry point for the backend service. Run with:
    uvicorn app.main:app --reload
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routes import health, video


# Configure logging
def setup_logging():
    """Configure application logging."""
    settings = get_settings()
    
    log_level = settings.get_log_level()
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    logging.basicConfig(
        level=getattr(logging, log_level),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Set third-party loggers to WARNING to reduce noise
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configured at {log_level} level")
    
    return logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown tasks:
    - Setup logging
    - Ensure output directories exist
    - Log startup information
    """
    # Startup
    logger = setup_logging()
    settings = get_settings()
    
    logger.info("=" * 80)
    logger.info("Educational Animation Video Generator - Starting Up")
    logger.info("=" * 80)
    logger.info(f"API Title: {settings.API_TITLE}")
    logger.info(f"API Version: {settings.API_VERSION}")
    logger.info(f"Output Directory: {settings.OUTPUT_DIR}")
    logger.info(f"Manim Quality: {settings.MANIM_QUALITY}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"LLM Configured: {bool(settings.LLM_API_KEY and settings.LLM_API_URL)}")
    
    # Ensure directories exist
    settings.ensure_directories()
    logger.info(f"Output directories created/verified:")
    logger.info(f"  - Videos: {settings.get_videos_dir()}")
    logger.info(f"  - Temp: {settings.get_tmp_dir()}")
    
    logger.info("Application startup complete")
    logger.info("=" * 80)
    
    yield
    
    # Shutdown
    logger.info("Application shutting down...")


# Create FastAPI application
app = FastAPI(
    title=get_settings().API_TITLE,
    version=get_settings().API_VERSION,
    description=get_settings().API_DESCRIPTION,
    lifespan=lifespan
)


# Configure CORS for development
# In production, you should restrict this to specific origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)


# Include routers
app.include_router(health.router)
app.include_router(video.router)


@app.get("/")
async def root():
    """
    Root endpoint with API information.
    
    Returns basic information about the API and links to documentation.
    """
    settings = get_settings()
    
    return {
        "name": settings.API_TITLE,
        "version": settings.API_VERSION,
        "description": settings.API_DESCRIPTION,
        "status": "running",
        "endpoints": {
            "health": "/api/health",
            "generate_video": "POST /api/generate-video",
            "check_job": "GET /api/jobs/{job_id}",
            "list_jobs": "GET /api/jobs",
            "download_video": "GET /api/videos/{filename}",
            "documentation": "/docs",
            "openapi_spec": "/openapi.json"
        },
        "usage": {
            "1_create_job": "POST /api/generate-video with VideoRequest body",
            "2_check_status": "GET /api/jobs/{job_id} to monitor progress",
            "3_download": "GET /api/videos/{filename} when status is COMPLETED"
        }
    }


if __name__ == "__main__":
    # This allows running the app directly with: python -m app.main
    # But the recommended way is: uvicorn app.main:app --reload
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.get_log_level().lower()
    )

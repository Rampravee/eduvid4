"""
Video generation API endpoints.

Provides endpoints for:
- Creating new video generation jobs
- Checking job status and progress
- Retrieving completed videos
"""

import logging
import uuid
from threading import Thread
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import FileResponse

from app.config import Settings, get_settings
from app.models import VideoRequest, VideoJob, VideoJobResponse
from app.storage import persistent_store as jobs_store
from app.services.video_orchestrator import process_video_job

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["video"])


@router.post("/generate-video", response_model=VideoJobResponse)
async def generate_video(
    request: VideoRequest,
    background_tasks: BackgroundTasks,
    settings: Settings = Depends(get_settings)
):
    """
    Create a new video generation job.
    
    This endpoint:
    1. Validates the request
    2. Creates a job with status PENDING
    3. Schedules background processing
    4. Returns the job ID for status tracking
    
    Args:
        request: Video generation request with description and parameters
        background_tasks: FastAPI background task scheduler
        settings: Application settings (injected)
        
    Returns:
        VideoJobResponse with job_id and initial status
        
    Example request:
        POST /api/generate-video
        {
            "description": "Show a sine wave with amplitude and period labeled",
            "duration_seconds": 30,
            "topic": "Trigonometry",
            "difficulty": "basic",
            "language": "en",
            "output_format": "mp4"
        }
        
    Example response:
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "PENDING",
            "progress": 0.0,
            "message": "Job created and queued for processing",
            "output_url": null,
            "animation_plan": null
        }
    """
    # Generate unique job ID
    job_id = str(uuid.uuid4())
    
    logger.info(f"Creating video generation job {job_id}")
    logger.debug(f"Request: {request.model_dump_json()}")
    
    # Create initial job record
    job = VideoJob(
        job_id=job_id,
        status="PENDING",
        progress=0.0,
        message="Job created and queued for processing",
        description=request.description,
        duration_seconds=request.duration_seconds,
        difficulty=request.difficulty,
        language=request.language,
        topic=request.topic,
        animation_plan=None,
        output_video_path=None,
        output_url=None,
        error_details=None,
        created_at=datetime.utcnow()
    )
    
    # Store the job
    jobs_store.create_job(job)
    
    # Schedule background processing
    # Using Thread instead of background_tasks for better control
    processing_thread = Thread(
        target=process_video_job,
        args=(job_id, request, settings),
        daemon=True
    )
    processing_thread.start()
    
    logger.info(f"Job {job_id} created and processing started")
    
    # Return response
    return VideoJobResponse(
        job_id=job.job_id,
        status=job.status,
        progress=job.progress,
        message=job.message,
        output_url=None,
        animation_plan=None
    )


@router.get("/jobs/{job_id}", response_model=VideoJobResponse)
async def get_job_status(job_id: str, settings: Settings = Depends(get_settings)):
    """
    Get the status and progress of a video generation job.
    
    Args:
        job_id: The unique job identifier returned from generate_video
        settings: Application settings (injected)
        
    Returns:
        VideoJobResponse with current status, progress, and output URL if completed
        
    Raises:
        HTTPException 404: If job_id is not found
        
    Example response (in progress):
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "PROCESSING",
            "progress": 0.65,
            "message": "Rendering animation scene 2 of 3",
            "output_url": null,
            "animation_plan": {...}
        }
        
    Example response (completed):
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "COMPLETED",
            "progress": 1.0,
            "message": "Video generation completed successfully",
            "output_url": "/api/videos/550e8400-e29b-41d4-a716-446655440000.mp4",
            "animation_plan": {...}
        }
    """
    logger.debug(f"Status check for job {job_id}")
    
    # Retrieve job from store
    job = jobs_store.get_job(job_id)
    
    if job is None:
        logger.warning(f"Job {job_id} not found")
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    # Build output URL if video is complete
    output_url = None
    if job.status == "COMPLETED" and job.output_video_path:
        # Convert file path to API URL
        output_url = f"/api/videos/{job_id}.{job.output_video_path.split('.')[-1]}"
    
    return VideoJobResponse(
        job_id=job.job_id,
        status=job.status,
        progress=job.progress,
        message=job.message,
        output_url=output_url,
        animation_plan=job.animation_plan,
        error_details=job.error_details if job.status == "FAILED" else None
    )


@router.get("/videos/{filename}")
async def download_video(filename: str, settings: Settings = Depends(get_settings)):
    """
    Download a completed video file.
    
    Args:
        filename: The video filename (e.g., "job_id.mp4")
        settings: Application settings (injected)
        
    Returns:
        FileResponse with the video file
        
    Raises:
        HTTPException 404: If video file not found
        
    Example:
        GET /api/videos/550e8400-e29b-41d4-a716-446655440000.mp4
    """
    video_path = settings.get_videos_dir() / filename
    
    if not video_path.exists():
        logger.warning(f"Video file not found: {video_path}")
        raise HTTPException(status_code=404, detail=f"Video {filename} not found")
    
    logger.info(f"Serving video file: {video_path}")
    
    return FileResponse(
        path=str(video_path),
        media_type="video/mp4",
        filename=filename
    )


@router.delete("/jobs/{job_id}")
async def cancel_job(job_id: str):
    """
    Cancel or delete a job.
    
    Note: This only removes the job record. If rendering is in progress,
    it may complete anyway (proper cancellation requires more complex thread management).
    
    Args:
        job_id: The job to cancel
        
    Returns:
        Success message
        
    Raises:
        HTTPException 404: If job not found
    """
    logger.info(f"Canceling job {job_id}")
    
    deleted = jobs_store.delete_job(job_id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return {"message": f"Job {job_id} has been canceled"}


@router.get("/jobs")
async def list_jobs():
    """
    List all jobs in the system.
    
    This is useful for debugging and monitoring.
    
    Returns:
        List of all jobs with their current status
    """
    jobs = jobs_store.list_all_jobs()
    
    return {
        "total": len(jobs),
        "jobs": [
            {
                "job_id": job.job_id,
                "status": job.status,
                "progress": job.progress,
                "message": job.message
            }
            for job in jobs
        ]
    }

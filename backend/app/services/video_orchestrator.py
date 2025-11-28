"""
Video orchestrator: coordinates the entire video generation pipeline.

This module manages the end-to-end workflow from request to rendered video,
updating job status at each step and handling errors gracefully.
"""

import logging
import traceback
from pathlib import Path

from app.config import Settings
from app.models import VideoRequest
from app.storage import persistent_store as jobs_store
from app.clients.llm_client import LLMClient
from app.services.text_parser import parse_description_to_plan
from app.services.scene_planner import prepare_plan_for_manim
from app.services.manim_renderer import render_animation_plan

logger = logging.getLogger(__name__)


def process_video_job(job_id: str, request: VideoRequest, settings: Settings) -> None:
    """
    Process a video generation job from start to finish.
    
    This function orchestrates the entire pipeline:
    1. Parse description into AnimationPlan
    2. Prepare plan for Manim rendering
    3. Render animation to video
    4. Update job status throughout
    
    This function is designed to run in a background thread/task.
    It updates the job store at each step so clients can track progress.
    
    Args:
        job_id: Unique identifier for this job
        request: The video generation request
        settings: Application settings
        
    The function catches all exceptions and stores them in the job's error_details.
    """
    logger.info(f"Starting video generation for job {job_id}")
    
    try:
        # ============================================================================
        # Step 1: Parse description into animation plan
        # ============================================================================
        jobs_store.update_job(
            job_id,
            status="PROCESSING",
            progress=0.05,
            message="Analyzing description and generating animation plan..."
        )
        
        llm_client = LLMClient(settings)
        animation_plan = parse_description_to_plan(request, llm_client)
        
        jobs_store.update_job(
            job_id,
            progress=0.25,
            message=f"Animation plan created with {len(animation_plan.scenes)} scenes",
            animation_plan=animation_plan
        )
        
        logger.info(f"Job {job_id}: Plan generated with {len(animation_plan.scenes)} scenes")
        
        # ============================================================================
        # Step 2: Prepare plan for Manim rendering
        # ============================================================================
        jobs_store.update_job(
            job_id,
            progress=0.35,
            message="Preparing animation plan for rendering..."
        )
        
        prepared_plan = prepare_plan_for_manim(animation_plan)
        
        jobs_store.update_job(
            job_id,
            progress=0.40,
            message="Animation plan prepared and validated",
            animation_plan=prepared_plan
        )
        
        logger.info(f"Job {job_id}: Plan prepared for Manim")
        
        # ============================================================================
        # Step 3: Build output path
        # ============================================================================
        output_path = str(settings.get_videos_dir() / f"{job_id}.{request.output_format}")
        
        # ============================================================================
        # Step 4: Render animation with Manim
        # ============================================================================
        jobs_store.update_job(
            job_id,
            progress=0.45,
            message="Generating Manim scene code..."
        )
        
        logger.info(f"Job {job_id}: Starting Manim rendering to {output_path}")
        
        # Update progress during rendering (simulate intermediate steps)
        jobs_store.update_job(
            job_id,
            progress=0.50,
            message="Rendering animation (this may take a few minutes)..."
        )
        
        # Perform the actual rendering
        rendered_path = render_animation_plan(prepared_plan, output_path, settings)
        
        jobs_store.update_job(
            job_id,
            progress=0.90,
            message="Animation rendered successfully"
        )
        
        logger.info(f"Job {job_id}: Rendering complete at {rendered_path}")
        
        # ============================================================================
        # Step 5: Finalize job
        # ============================================================================
        
        # Verify output file exists
        if not Path(rendered_path).exists():
            raise RuntimeError(f"Rendered video file not found at {rendered_path}")
        
        # Get file size for logging
        file_size = Path(rendered_path).stat().st_size
        logger.info(f"Job {job_id}: Output file size: {file_size / 1024 / 1024:.2f} MB")
        
        # Mark job as completed
        jobs_store.update_job(
            job_id,
            status="COMPLETED",
            progress=1.0,
            message="Video generation completed successfully",
            output_video_path=rendered_path
        )
        
        logger.info(f"Job {job_id}: COMPLETED successfully")
        
    except Exception as e:
        # ============================================================================
        # Error handling
        # ============================================================================
        error_msg = str(e)
        stack_trace = traceback.format_exc()
        
        logger.error(f"Job {job_id} FAILED: {error_msg}")
        logger.debug(f"Stack trace:\n{stack_trace}")
        
        # Determine progress based on where we failed
        current_job = jobs_store.get_job(job_id)
        failed_progress = current_job.progress if current_job else 0.5
        
        # Update job with error details
        jobs_store.update_job(
            job_id,
            status="FAILED",
            progress=failed_progress,
            message=f"Video generation failed: {error_msg}",
            error_details=stack_trace
        )
        
        logger.error(f"Job {job_id}: Marked as FAILED")


def estimate_render_time(plan, settings: Settings) -> float:
    """
    Estimate how long rendering will take (in seconds).
    
    This is a rough heuristic based on:
    - Total duration of animation
    - Number of scenes
    - Quality setting
    
    Args:
        plan: The animation plan
        settings: Application settings
        
    Returns:
        Estimated render time in seconds
    """
    # Base time: roughly 2x the animation duration for medium quality
    base_time = plan.total_duration * 2
    
    # Adjust for quality
    quality_multipliers = {
        "low_quality": 0.5,
        "medium_quality": 1.0,
        "high_quality": 2.0,
        "production_quality": 4.0
    }
    quality_mult = quality_multipliers.get(settings.MANIM_QUALITY, 1.0)
    
    # Adjust for number of scenes (more scenes = more complexity)
    scene_mult = 1 + (len(plan.scenes) * 0.1)
    
    estimated_time = base_time * quality_mult * scene_mult
    
    return estimated_time


def get_progress_percentage(job_id: str) -> float:
    """
    Get the current progress of a job as a percentage.
    
    Args:
        job_id: The job identifier
        
    Returns:
        Progress from 0.0 to 1.0, or 0.0 if job not found
    """
    job = jobs_store.get_job(job_id)
    if job:
        return job.progress
    return 0.0

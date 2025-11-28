"""
Thread-safe in-memory job store for managing video generation jobs.

This module provides a simple but production-ready storage layer for tracking
video generation jobs. Uses threading.Lock to ensure thread safety across
concurrent requests.
"""

import threading
from typing import Dict, Optional

from app.models import VideoJob


# Global job store - dictionary mapping job_id to VideoJob
_jobs: Dict[str, VideoJob] = {}

# Lock for thread-safe operations
_lock = threading.Lock()


def create_job(job: VideoJob) -> None:
    """
    Create a new job in the store.
    
    Args:
        job: The VideoJob instance to store
        
    Thread-safe: Yes
    """
    with _lock:
        _jobs[job.job_id] = job


def get_job(job_id: str) -> Optional[VideoJob]:
    """
    Retrieve a job by its ID.
    
    Args:
        job_id: The unique identifier for the job
        
    Returns:
        The VideoJob instance if found, None otherwise
        
    Thread-safe: Yes
    """
    with _lock:
        job = _jobs.get(job_id)
        # Return a copy to prevent external modifications
        return job.model_copy(deep=True) if job else None


def update_job(job_id: str, **fields) -> Optional[VideoJob]:
    """
    Update specific fields of a job.
    
    Args:
        job_id: The unique identifier for the job
        **fields: Field names and values to update (e.g., status="COMPLETED", progress=1.0)
        
    Returns:
        The updated VideoJob instance if found, None otherwise
        
    Example:
        update_job("job_123", status="PROCESSING", progress=0.5, message="Rendering scene 1")
        
    Thread-safe: Yes
    """
    with _lock:
        job = _jobs.get(job_id)
        if job is None:
            return None
        
        # Update the job fields
        for field_name, field_value in fields.items():
            if hasattr(job, field_name):
                setattr(job, field_name, field_value)
        
        # Store the updated job
        _jobs[job_id] = job
        
        # Return a copy
        return job.model_copy(deep=True)


def delete_job(job_id: str) -> bool:
    """
    Delete a job from the store.
    
    Args:
        job_id: The unique identifier for the job
        
    Returns:
        True if the job was deleted, False if not found
        
    Thread-safe: Yes
    """
    with _lock:
        if job_id in _jobs:
            del _jobs[job_id]
            return True
        return False


def list_all_jobs() -> list[VideoJob]:
    """
    List all jobs in the store.
    
    Returns:
        List of all VideoJob instances
        
    Thread-safe: Yes
    """
    with _lock:
        return [job.model_copy(deep=True) for job in _jobs.values()]


def get_job_count() -> int:
    """
    Get the total number of jobs in the store.
    
    Returns:
        Number of jobs currently stored
        
    Thread-safe: Yes
    """
    with _lock:
        return len(_jobs)


def clear_all_jobs() -> None:
    """
    Clear all jobs from the store.
    
    WARNING: This is primarily for testing. Use with caution in production.
    
    Thread-safe: Yes
    """
    with _lock:
        _jobs.clear()

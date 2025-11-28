"""
Test video generation with direct pipeline access
This bypasses the API job store issue
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.orchestrator import VideoGenerationOrchestrator
from app.models.schemas import VideoGenerationRequest
from app.core.job_manager import JobStatus

async def test_video_generation():
    """Test video generation directly"""
    
    # Create request
    request = VideoGenerationRequest(
        description="Create a simple animation showing a blue circle expanding from the center of the screen",
        duration_seconds=10,
        difficulty="basic",
        language="en",
        topic="Geometry"
    )
    
    print(f"\n{'='*70}")
    print("TESTING VIDEO GENERATION")
    print(f"{'='*70}")
    print(f"Description: {request.description}")
    print(f"Duration: {request.duration_seconds}s")
    print(f"Difficulty: {request.difficulty}")
    print(f"{'='*70}\n")
    
    # Create orchestrator
    orchestrator = VideoGenerationOrchestrator()
    
    # Create job
    job_id = orchestrator.create_job(request)
    print(f"✓ Job created: {job_id}\n")
    
    # Start generation
    orchestrator.start_generation(job_id)
    print("✓ Generation started\n")
    
    # Poll for completion
    max_attempts = 60
    attempt = 0
    
    while attempt < max_attempts:
        job = orchestrator.get_job(job_id)
        
        if not job:
            print("❌ Job not found!")
            return
        
        print(f"[{attempt+1}/{max_attempts}] Status: {job.status.value} | Progress: {int(job.progress * 100)}% | {job.message}")
        
        if job.status == JobStatus.COMPLETED:
            print(f"\n{'='*70}")
            print("✅ VIDEO GENERATION COMPLETED!")
            print(f"{'='*70}")
            print(f"Video path: {job.output_video_path}")
            print(f"Output URL: {job.output_url}")
            print(f"{'='*70}\n")
            
            if job.output_video_path:
                video_path = Path(job.output_video_path)
                if video_path.exists():
                    size_kb = video_path.stat().st_size / 1024
                    print(f"File size: {size_kb:.2f} KB")
                    print(f"Full path: {video_path.absolute()}")
            
            return
        
        elif job.status == JobStatus.FAILED:
            print(f"\n{'='*70}")
            print("❌ VIDEO GENERATION FAILED!")
            print(f"{'='*70}")
            print(f"Error: {job.error_details}")
            print(f"{'='*70}\n")
            return
        
        await asyncio.sleep(2)
        attempt += 1
    
    print("\n⏱️ Timeout - job still running")

if __name__ == "__main__":
    asyncio.run(test_video_generation())

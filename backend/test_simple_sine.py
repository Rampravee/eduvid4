"""
Test with simple sine wave (no LaTeX required)
"""
import sys
sys.path.insert(0, 'c:\\Users\\RAMPRAVEEN\\Desktop\\FINAL\\backend')

from app.config import get_settings
from app.models import VideoRequest, VideoJob
from app.storage import jobs_store
from app.services.video_orchestrator import process_video_job
import uuid
from pathlib import Path

print("="*70)
print("SIMPLE SINE WAVE ANIMATION TEST")
print("="*70)

# Simple sine wave description (works without LaTeX)
simple_description = "Show a simple red sine wave moving across the screen"

print(f"\nInput: {simple_description}")
print(f"Duration: 5 seconds")

job_id = str(uuid.uuid4())
job = VideoJob(
    job_id=job_id,
    status="PENDING",
    progress=0.0,
    message="Starting...",
    animation_plan=None,
    output_video_path=None,
    error_details=None
)
jobs_store.create_job(job)

request = VideoRequest(
    description=simple_description,
    duration_seconds=5,
    difficulty="basic"
)

settings = get_settings()

print("\nGenerating animation...")
try:
    process_video_job(job_id, request, settings)
    
    final_job = jobs_store.get_job(job_id)
    if final_job and final_job.status == "COMPLETED":
        video_path = Path(final_job.output_video_path)
        size_mb = video_path.stat().st_size / (1024 * 1024)
        print(f"\n{'='*70}")
        print("✓ SUCCESS!")
        print(f"{'='*70}")
        print(f"Video: {video_path.name}")
        print(f"Size: {size_mb:.2f} MB")
        print(f"Location: {video_path.absolute()}")
        print(f"\nOpen with: {video_path.absolute()}")
    else:
        print(f"\n✗ FAILED: {final_job.error_details if final_job else 'Job not found'}")
        
except Exception as e:
    print(f"\n✗ Error: {e}")

print(f"{'='*70}")

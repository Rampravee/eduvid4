"""Direct test of the video generation pipeline without API"""
import sys
sys.path.insert(0, 'c:\\Users\\RAMPRAVEEN\\Desktop\\FINAL\\backend')

from app.config import get_settings
from app.models import VideoRequest
from app.storage import jobs_store
from app.services.video_orchestrator import process_video_job
import uuid

# Create a test job
job_id = str(uuid.uuid4())
print(f"Testing with job ID: {job_id}")

from app.models import VideoJob

job = VideoJob(
    job_id=job_id,
    status="PENDING",
    progress=0.0,
    message="Test job",
    animation_plan=None,
    output_video_path=None,
    error_details=None
)

jobs_store.create_job(job)
print("Job created in store")

# Check job exists
retrieved = jobs_store.get_job(job_id)
print(f"Job retrieved: {retrieved is not None}")

# Create request
request = VideoRequest(
    description="Test sine wave",
    duration_seconds=5,
    difficulty="basic"
)

settings = get_settings()

# Try to process
print("Starting processing...")
try:
    process_video_job(job_id, request, settings)
    print("Processing completed")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

# Check final state
final_job = jobs_store.get_job(job_id)
if final_job:
    print(f"Final status: {final_job.status}")
    print(f"Final message: {final_job.message}")
    if final_job.error_details:
        print(f"Error details: {final_job.error_details}")
else:
    print("Job not found after processing!")

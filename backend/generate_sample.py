"""
Generate a sample video using the direct pipeline (bypassing API threading issues)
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
print("EDUCATIONAL ANIMATION VIDEO GENERATOR - SAMPLE TEST")
print("="*70)

# Sample Input: Pythagorean Theorem Animation
sample_description = """
Animate the Pythagorean theorem: show a right triangle with sides a=3, b=4, 
and hypotenuse c=5. Display squares on each side to visualize a² + b² = c².
Show the calculation: 9 + 16 = 25.
"""

print("\nSample Input:")
print(f"  Description: {sample_description.strip()}")
print(f"  Duration: 15 seconds")
print(f"  Difficulty: intermediate")

# Create job
job_id = str(uuid.uuid4())
print(f"\n[1/5] Creating job {job_id}...")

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
print("      ✓ Job created in store")

# Create request
request = VideoRequest(
    description=sample_description,
    duration_seconds=15,
    difficulty="intermediate"
)

settings = get_settings()

# Process the video
print("\n[2/5] Processing video generation pipeline...")
try:
    process_video_job(job_id, request, settings)
    print("      ✓ Pipeline completed")
except Exception as e:
    print(f"      ✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Check final state
print("\n[3/5] Checking final job status...")
final_job = jobs_store.get_job(job_id)

if final_job:
    print(f"      Status: {final_job.status}")
    print(f"      Progress: {final_job.progress * 100}%")
    print(f"      Message: {final_job.message}")
    
    if final_job.status == "COMPLETED":
        print("\n[4/5] Animation plan details:")
        if final_job.animation_plan:
            print(f"      Total duration: {final_job.animation_plan.total_duration}s")
            print(f"      Number of scenes: {len(final_job.animation_plan.scenes)}")
            for i, scene in enumerate(final_job.animation_plan.scenes, 1):
                print(f"      Scene {i}: {len(scene.objects)} objects, {len(scene.actions)} actions")
        
        print("\n[5/5] Checking output video:")
        if final_job.output_video_path:
            video_path = Path(final_job.output_video_path)
            if video_path.exists():
                size_mb = video_path.stat().st_size / (1024 * 1024)
                print(f"      ✓ Video created: {video_path}")
                print(f"      ✓ File size: {size_mb:.2f} MB")
                print(f"\n{'='*70}")
                print("SUCCESS! Sample video generated successfully!")
                print(f"{'='*70}")
                print(f"\nVideo location: {video_path.absolute()}")
                print("\nYou can play this video with any media player.")
            else:
                print(f"      ✗ Video file not found at: {video_path}")
        else:
            print("      ✗ No output video path in job")
    elif final_job.status == "FAILED":
        print(f"\n✗ Generation failed!")
        print(f"Error details: {final_job.error_details}")
else:
    print("      ✗ Job not found after processing!")

print(f"\n{'='*70}")

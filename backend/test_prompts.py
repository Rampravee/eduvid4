"""
Test different animation prompts
"""
import sys
sys.path.insert(0, 'c:\\Users\\RAMPRAVEEN\\Desktop\\FINAL\\backend')

from app.config import get_settings
from app.models import VideoRequest, VideoJob
from app.storage import jobs_store
from app.services.video_orchestrator import process_video_job
import uuid
from pathlib import Path

def test_animation(description, duration=8):
    """Test a single animation prompt"""
    print(f"\n{'='*70}")
    print(f"PROMPT: {description}")
    print(f"{'='*70}")
    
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
        description=description,
        duration_seconds=duration,
        difficulty="basic"
    )
    
    settings = get_settings()
    
    try:
        process_video_job(job_id, request, settings)
        
        final_job = jobs_store.get_job(job_id)
        if final_job and final_job.status == "COMPLETED":
            video_path = Path(final_job.output_video_path)
            size_mb = video_path.stat().st_size / (1024 * 1024)
            print(f"\n✓ SUCCESS!")
            print(f"  Video: {video_path.name}")
            print(f"  Size: {size_mb:.2f} MB")
            print(f"  Location: {video_path.absolute()}")
            return True
        else:
            error = final_job.error_details if final_job else 'Job not found'
            # Only show first line of error
            error_line = error.split('\n')[0] if error else 'Unknown error'
            print(f"\n✗ FAILED: {error_line}")
            return False
            
    except Exception as e:
        print(f"\n✗ Error: {str(e)[:100]}")
        return False

# Test different prompts
print("\n" + "="*70)
print("TESTING DIFFERENT ANIMATION PROMPTS")
print("="*70)

prompts = [
    "Animate a growing blue circle that expands from the center",
    "Show a rotating square changing colors from red to blue",
    "Create a simple bouncing ball animation",
    "Display three circles appearing one by one in different colors",
    "Animate text that says Hello World fading in",
]

results = []
for i, prompt in enumerate(prompts, 1):
    print(f"\n[Test {i}/{len(prompts)}]")
    success = test_animation(prompt, duration=6)
    results.append((prompt, success))

# Summary
print(f"\n{'='*70}")
print("SUMMARY")
print(f"{'='*70}")
for prompt, success in results:
    status = "✓" if success else "✗"
    print(f"{status} {prompt[:60]}")

success_count = sum(1 for _, s in results if s)
print(f"\nSuccess Rate: {success_count}/{len(prompts)} ({success_count*100//len(prompts)}%)")
print(f"{'='*70}\n")

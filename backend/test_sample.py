"""
Sample test script to generate an educational animation video
"""
import requests
import json
import time

# API endpoint
base_url = "http://127.0.0.1:8000"

# Create a sample video request
print("=" * 70)
print("Creating sample sine wave animation...")
print("=" * 70)

payload = {
    "description": "Animate a sine wave function with a red curve that moves smoothly across the screen",
    "duration_seconds": 10,
    "difficulty": "basic"
}

try:
    # Submit the job
    response = requests.post(f"{base_url}/api/generate-video", json=payload)
    response.raise_for_status()
    
    result = response.json()
    job_id = result["job_id"]
    
    print(f"\n✓ Job created successfully!")
    print(f"  Job ID: {job_id}")
    print(f"  Status: {result['status']}")
    print(f"\nMonitoring job progress...\n")
    
    # Poll for completion
    while True:
        try:
            status_response = requests.get(f"{base_url}/api/jobs/{job_id}")
            status_response.raise_for_status()
            job_status = status_response.json()
        except requests.exceptions.HTTPError as e:
            print(f"\n\nDebug: HTTP Error - {e}")
            print(f"Response: {status_response.text if 'status_response' in locals() else 'No response'}")
            # Try to list all jobs to debug
            try:
                all_jobs = requests.get(f"{base_url}/api/jobs")
                print(f"All jobs: {all_jobs.json()}")
            except:
                pass
            raise
        
        status = job_status["status"]
        progress = job_status.get("progress", 0.0)
        
        # Progress bar
        bar_length = 40
        filled = int(bar_length * progress)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        print(f"\r[{bar}] {progress*100:.1f}% - {status}", end="", flush=True)
        
        if status == "COMPLETED":
            print("\n\n✓ Video generation completed!")
            print(f"  Output: {job_status.get('output_url', 'N/A')}")
            print(f"  Duration: {job_status.get('duration_seconds', 'N/A')}s")
            if job_status.get('animation_plan'):
                print(f"  Scenes: {len(job_status['animation_plan'].get('scenes', []))}")
            break
        elif status == "FAILED":
            print(f"\n\n✗ Job failed!")
            print(f"  Error: {job_status.get('error_message', 'Unknown error')}")
            break
        
        time.sleep(1)
    
    print("\n" + "=" * 70)
    
except requests.exceptions.ConnectionError:
    print("\n✗ Error: Could not connect to server")
    print("  Make sure the server is running: uvicorn app.main:app --reload")
except Exception as e:
    print(f"\n✗ Error: {str(e)}")

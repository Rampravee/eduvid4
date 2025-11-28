import requests
import time

url = "http://127.0.0.1:8000/api/generate-video"
payload = {
    "description": "Animate a sine wave",
    "duration_seconds": 5,
    "difficulty": "basic"
}

print("Creating job...")
r = requests.post(url, json=payload)
result = r.json()
job_id = result["job_id"]
print(f"Job ID: {job_id}")

print("\nWaiting 10 seconds...")
for i in range(10):
    time.sleep(1)
    print(f"{i+1}...", end=" ", flush=True)

print("\n\nChecking job status...")
try:
    status_r = requests.get(f"http://127.0.0.1:8000/api/jobs/{job_id}")
    print(f"Status code: {status_r.status_code}")
    print(f"Response: {status_r.json()}")
except Exception as e:
    print(f"Error: {e}")

print("\nListing all jobs...")
try:
    all_r = requests.get("http://127.0.0.1:8000/api/jobs")
    print(f"All jobs: {all_r.json()}")
except Exception as e:
    print(f"Error: {e}")

# API Usage Examples

This document provides practical examples for using the Educational Animation Video Generator API.

## Table of Contents
- [Basic Usage Flow](#basic-usage-flow)
- [Example Requests](#example-requests)
- [Python Client Examples](#python-client-examples)
- [cURL Examples](#curl-examples)
- [Response Examples](#response-examples)

## Basic Usage Flow

```
1. POST /api/generate-video    → Returns job_id
2. GET /api/jobs/{job_id}       → Poll for status/progress
3. GET /api/videos/{filename}   → Download when complete
```

---

## Example Requests

### 1. Simple Circle Animation

```json
{
  "description": "Show a blue circle appearing in the center",
  "duration_seconds": 10,
  "topic": "Basic Shapes",
  "difficulty": "basic"
}
```

### 2. Sine Wave with Labels

```json
{
  "description": "Draw a sine wave graph from -π to π, label the amplitude and period, and show a point moving along the curve",
  "duration_seconds": 30,
  "topic": "Trigonometry",
  "difficulty": "intermediate"
}
```

### 3. Pythagorean Theorem

```json
{
  "description": "Demonstrate the Pythagorean theorem using a right triangle with sides 3, 4, and 5. Show squares growing on each side and highlight that 9 + 16 = 25",
  "duration_seconds": 45,
  "topic": "Geometry",
  "difficulty": "basic"
}
```

### 4. Vector Addition

```json
{
  "description": "Show vector addition visually. Start with a red vector pointing right, add a blue vector pointing up, then show the green resultant vector",
  "duration_seconds": 25,
  "topic": "Vectors",
  "difficulty": "intermediate"
}
```

### 5. Bubble Sort Visualization

```json
{
  "description": "Visualize bubble sort algorithm using colored bars of different heights. Show the comparison and swapping of adjacent elements step by step",
  "duration_seconds": 60,
  "topic": "Algorithms",
  "difficulty": "advanced"
}
```

### 6. Quadratic Function

```json
{
  "description": "Plot the parabola y = x squared, show the vertex at the origin, and animate a point moving along the curve from -3 to 3",
  "duration_seconds": 35,
  "topic": "Algebra",
  "difficulty": "intermediate"
}
```

### 7. Circle Properties

```json
{
  "description": "Draw a circle, show the radius as a red line, animate the circumference being traced, and display the formula πr²",
  "duration_seconds": 40,
  "topic": "Geometry",
  "difficulty": "basic"
}
```

---

## Python Client Examples

### Basic Client

```python
import requests
import time

class AnimationClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def create_video(self, description, duration_seconds=30, **kwargs):
        """Create a new video generation job."""
        url = f"{self.base_url}/api/generate-video"
        
        payload = {
            "description": description,
            "duration_seconds": duration_seconds,
            **kwargs
        }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        return response.json()["job_id"]
    
    def get_status(self, job_id):
        """Get job status and progress."""
        url = f"{self.base_url}/api/jobs/{job_id}"
        
        response = requests.get(url)
        response.raise_for_status()
        
        return response.json()
    
    def wait_for_completion(self, job_id, poll_interval=5, timeout=600):
        """Wait for a job to complete."""
        start_time = time.time()
        
        while True:
            if time.time() - start_time > timeout:
                raise TimeoutError(f"Job {job_id} did not complete within {timeout}s")
            
            status = self.get_status(job_id)
            
            print(f"[{status['status']}] {status['progress']*100:.0f}% - {status['message']}")
            
            if status["status"] == "COMPLETED":
                return status
            elif status["status"] == "FAILED":
                raise RuntimeError(f"Job failed: {status.get('error_details')}")
            
            time.sleep(poll_interval)
    
    def download_video(self, job_id, output_path):
        """Download completed video."""
        status = self.get_status(job_id)
        
        if status["status"] != "COMPLETED":
            raise ValueError(f"Job {job_id} is not completed")
        
        video_url = f"{self.base_url}{status['output_url']}"
        
        response = requests.get(video_url)
        response.raise_for_status()
        
        with open(output_path, "wb") as f:
            f.write(response.content)
        
        print(f"Video saved to {output_path}")


# Usage example
if __name__ == "__main__":
    client = AnimationClient()
    
    # Create video
    job_id = client.create_video(
        description="Show a sine wave with labeled amplitude",
        duration_seconds=20,
        topic="Trigonometry",
        difficulty="basic"
    )
    
    print(f"Job created: {job_id}")
    
    # Wait for completion
    result = client.wait_for_completion(job_id)
    
    # Download video
    client.download_video(job_id, f"{job_id}.mp4")
```

### Batch Processing Example

```python
import asyncio
import aiohttp

async def create_multiple_videos():
    """Create multiple videos concurrently."""
    
    descriptions = [
        "Show a blue circle",
        "Plot a sine wave",
        "Draw a triangle",
        "Show vector addition"
    ]
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        
        for desc in descriptions:
            task = session.post(
                "http://localhost:8000/api/generate-video",
                json={
                    "description": desc,
                    "duration_seconds": 15
                }
            )
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        
        job_ids = []
        for response in responses:
            data = await response.json()
            job_ids.append(data["job_id"])
        
        return job_ids

# Run it
job_ids = asyncio.run(create_multiple_videos())
print(f"Created {len(job_ids)} jobs: {job_ids}")
```

---

## cURL Examples

### Windows PowerShell

```powershell
# Create video job
$response = Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/generate-video" -ContentType "application/json" -Body '{
  "description": "Show a sine wave",
  "duration_seconds": 30
}'

$jobId = $response.job_id
Write-Host "Job ID: $jobId"

# Check status
Invoke-RestMethod -Uri "http://localhost:8000/api/jobs/$jobId"

# Download video (when complete)
Invoke-WebRequest -Uri "http://localhost:8000/api/videos/$jobId.mp4" -OutFile "$jobId.mp4"
```

### Linux/macOS

```bash
# Create video job
JOB_ID=$(curl -s -X POST "http://localhost:8000/api/generate-video" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Show a sine wave",
    "duration_seconds": 30
  }' | jq -r '.job_id')

echo "Job ID: $JOB_ID"

# Check status
curl "http://localhost:8000/api/jobs/$JOB_ID" | jq

# Download video (when complete)
curl -O "http://localhost:8000/api/videos/$JOB_ID.mp4"
```

### Polling Script (PowerShell)

```powershell
# poll-job.ps1
param($JobId)

while ($true) {
    $status = Invoke-RestMethod -Uri "http://localhost:8000/api/jobs/$JobId"
    
    $progress = [math]::Round($status.progress * 100)
    Write-Host "[$($status.status)] $progress% - $($status.message)"
    
    if ($status.status -eq "COMPLETED") {
        Write-Host "Video ready: $($status.output_url)" -ForegroundColor Green
        break
    }
    
    if ($status.status -eq "FAILED") {
        Write-Host "Job failed!" -ForegroundColor Red
        Write-Host $status.error_details
        break
    }
    
    Start-Sleep -Seconds 3
}
```

---

## Response Examples

### Job Created (Initial Response)

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING",
  "progress": 0.0,
  "message": "Job created and queued for processing",
  "output_url": null,
  "animation_plan": null,
  "error_details": null
}
```

### Job Processing (Mid-Execution)

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PROCESSING",
  "progress": 0.65,
  "message": "Rendering animation scene 2 of 3",
  "output_url": null,
  "animation_plan": {
    "plan_id": "plan_abc123",
    "description": "Show a sine wave",
    "total_duration": 30.0,
    "scenes": [
      {
        "scene_id": "scene_001",
        "title": "Sine Wave Introduction",
        "description": "Show sine wave graph with labels",
        "start_time": 0.0,
        "end_time": 15.0,
        "objects": [
          {
            "id": "axes",
            "type": "axis",
            "params": {
              "x_range": [-4, 4],
              "y_range": [-2, 2]
            }
          },
          {
            "id": "sine_graph",
            "type": "graph",
            "params": {
              "function": "sin",
              "color": "BLUE"
            }
          }
        ],
        "actions": [
          {
            "id": "act_001",
            "target_object_id": "axes",
            "action_type": "create",
            "params": {},
            "start_time": 0.0,
            "end_time": 1.0
          },
          {
            "id": "act_002",
            "target_object_id": "sine_graph",
            "action_type": "create",
            "params": {"run_time": 2},
            "start_time": 1.0,
            "end_time": 3.0
          }
        ]
      }
    ]
  },
  "error_details": null
}
```

### Job Completed

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "COMPLETED",
  "progress": 1.0,
  "message": "Video generation completed successfully",
  "output_url": "/api/videos/550e8400-e29b-41d4-a716-446655440000.mp4",
  "animation_plan": { ... },
  "error_details": null
}
```

### Job Failed

```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "FAILED",
  "progress": 0.45,
  "message": "Video generation failed: Manim rendering error",
  "output_url": null,
  "animation_plan": { ... },
  "error_details": "Traceback (most recent call last):\n  File ...\n  RuntimeError: Manim rendering failed"
}
```

---

## Testing Tips

1. **Start Simple**: Test with basic shapes before complex animations
2. **Use Low Quality**: Set `MANIM_QUALITY=low_quality` for faster testing
3. **Monitor Progress**: Poll job status every 2-5 seconds
4. **Check Logs**: Enable DEBUG mode to see detailed execution
5. **Handle Errors**: Always check for FAILED status and error_details

---

## Common Patterns

### Retry Failed Jobs

```python
def create_with_retry(client, description, max_retries=3):
    for attempt in range(max_retries):
        try:
            job_id = client.create_video(description)
            result = client.wait_for_completion(job_id)
            return result
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            print(f"Attempt {attempt + 1} failed, retrying...")
            time.sleep(5)
```

### Queue Multiple Jobs

```python
jobs = []

for desc in descriptions:
    job_id = client.create_video(desc)
    jobs.append(job_id)

# Wait for all
for job_id in jobs:
    result = client.wait_for_completion(job_id)
    client.download_video(job_id, f"videos/{job_id}.mp4")
```

---

For more information, see README.md and DEBUG.md

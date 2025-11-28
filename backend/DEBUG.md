# Debugging Guide - Educational Animation Video Generator

This guide helps you troubleshoot common issues with the backend system.

## 🔍 Quick Diagnostics

### Check System Health

```powershell
# 1. Check if server is running
curl http://localhost:8000/api/health

# Expected response:
# {"status": "ok"}

# 2. Check if Manim is installed
manim --version

# Expected response:
# Manim Community v0.18.0 (or similar)

# 3. Check if FFmpeg is installed
ffmpeg -version

# Expected response:
# ffmpeg version ... (should show version info)

# 4. Check Python version
python --version

# Expected response:
# Python 3.11.x or higher
```

## 🚨 Common Issues & Solutions

### 1. Server Won't Start

#### **Issue:** `ModuleNotFoundError: No module named 'fastapi'`

**Cause:** Dependencies not installed or wrong virtual environment

**Solution:**
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

#### **Issue:** `Address already in use`

**Cause:** Port 8000 is occupied by another process

**Solution:**
```powershell
# Option 1: Use a different port
uvicorn app.main:app --port 8001

# Option 2: Kill the process on port 8000 (Windows)
netstat -ano | findstr :8000
# Find the PID and kill it
taskkill /PID <PID> /F
```

#### **Issue:** `ImportError: cannot import name 'BaseSettings'`

**Cause:** Wrong version of pydantic-settings

**Solution:**
```powershell
pip install --upgrade pydantic-settings==2.1.0
```

---

### 2. Manim Not Found

#### **Issue:** `manim: command not found` or `'manim' is not recognized`

**Cause:** Manim not installed or not in PATH

**Solution:**
```powershell
# Install Manim
pip install manim

# Verify installation
pip show manim

# If installed but not found, try:
python -m manim --version
```

#### **Issue:** Manim renders fail silently

**Cause:** Missing FFmpeg or LaTeX

**Solution:**

**For FFmpeg:**
```powershell
# Windows: Download from ffmpeg.org and add to PATH
# Test with:
ffmpeg -version
```

**For LaTeX (needed for math formulas):**
- Windows: Install [MiKTeX](https://miktex.org/download)
- macOS: `brew install --cask mactex`
- Linux: `sudo apt install texlive-full`

---

### 3. Jobs Stuck in "PROCESSING"

#### **Issue:** Job never completes, progress stops

**Cause:** Manim rendering crashed without proper error handling

**Solution:**

1. **Check job error details:**
```powershell
curl http://localhost:8000/api/jobs/{job_id}
# Look at the "error_details" field
```

2. **Enable debug logging:**
```env
# In .env file
DEBUG=true
LOG_LEVEL=DEBUG
```

3. **Check Manim output manually:**
```powershell
# Navigate to output/tmp directory
cd output\tmp

# Find the generated scene file (scene_*.py)
# Run it manually
manim -pql scene_<job_id>.py GeneratedScene
```

4. **Common Manim errors:**
   - **Missing object parameters**: Check that all objects have required params
   - **Invalid LaTeX**: Math formulas must use valid LaTeX syntax
   - **Circular references**: Objects referenced before creation

---

### 4. Video Generation Fails

#### **Issue:** `RuntimeError: Manim rendering failed`

**Cause:** Various Manim execution errors

**Solution:**

1. **Check Manim quality setting:**
```env
# Try lower quality first
MANIM_QUALITY=low_quality
```

2. **Verify output directory permissions:**
```powershell
# Ensure OUTPUT_DIR exists and is writable
mkdir output\videos
mkdir output\tmp
```

3. **Test Manim manually:**
```powershell
# Create a test file
echo "from manim import *
class TestScene(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle))
" > test_scene.py

# Render it
manim -pql test_scene.py TestScene
```

If this fails, Manim itself has issues - reinstall it:
```powershell
pip uninstall manim
pip install manim
```

---

### 5. Output Video Not Found

#### **Issue:** Job status is "COMPLETED" but video file doesn't exist

**Cause:** Manim rendered to unexpected location

**Solution:**

1. **Search for the video:**
```powershell
# Search in output directory
Get-ChildItem -Recurse -Filter "*.mp4" output\
```

2. **Check Manim's default output:**
```powershell
# Manim typically outputs to media/videos/
ls output\tmp\media\videos\
```

3. **Verify settings:**
```python
# Check OUTPUT_DIR setting
from app.config import get_settings
settings = get_settings()
print(settings.get_videos_dir())
```

---

### 6. LLM Integration Issues

#### **Issue:** `LLM API call failed`

**Cause:** Invalid API key or network issues

**Solution:**

1. **System works without LLM** - it uses fallback templates
```env
# Remove or comment out LLM settings to use fallback
# LLM_API_KEY=
# LLM_API_URL=
```

2. **Verify API credentials:**
```powershell
# Test API manually
curl -X POST https://api.openai.com/v1/chat/completions `
  -H "Authorization: Bearer YOUR_API_KEY" `
  -H "Content-Type: application/json" `
  -d '{"model": "gpt-3.5-turbo", "messages": [{"role": "user", "content": "test"}]}'
```

3. **Check network connectivity:**
```powershell
Test-NetConnection api.openai.com -Port 443
```

---

### 7. JSON Parsing Errors

#### **Issue:** `Failed to parse LLM output`

**Cause:** LLM returned malformed JSON

**Solution:**

**The system automatically falls back to safe templates**, but you can improve parsing:

1. **Check the raw LLM output in logs:**
   - Enable DEBUG mode
   - Look for "Failed to parse LLM output" messages
   - See what JSON was returned

2. **Test JSON parsing manually:**
```python
from app.services.text_parser import _parse_json_robustly

# Test with sample JSON
json_str = '{"scenes": []}'
result = _parse_json_robustly(json_str)
print(result)
```

---

### 8. Permission Errors

#### **Issue:** `PermissionError: [Errno 13] Permission denied`

**Cause:** Cannot write to output directory

**Solution:**

1. **Run as administrator** (Windows)

2. **Change output directory:**
```env
# In .env
OUTPUT_DIR=C:\Users\YourName\Videos\animations
```

3. **Check directory permissions:**
```powershell
# Windows - grant full control
icacls output /grant Everyone:(OI)(CI)F
```

---

### 9. Memory Issues

#### **Issue:** Server crashes with large animations

**Cause:** Manim rendering is memory-intensive

**Solution:**

1. **Reduce video duration:**
   - Keep duration_seconds <= 60 for complex animations
   - Use lower quality settings

2. **Limit concurrent jobs:**
   - Process one job at a time
   - Wait for completion before submitting new jobs

3. **Increase system resources:**
   - Close other applications
   - Consider using cloud instance with more RAM

---

### 10. Slow Rendering

#### **Issue:** Videos take very long to render

**Cause:** High quality settings or complex animations

**Solution:**

1. **Use lower quality:**
```env
MANIM_QUALITY=low_quality
```

Quality comparison:
- `low_quality`: ~30-60 seconds for 30s video
- `medium_quality`: ~1-3 minutes for 30s video
- `high_quality`: ~5-10 minutes for 30s video
- `production_quality`: ~10-20 minutes for 30s video

2. **Simplify animations:**
   - Reduce number of objects
   - Fewer scenes
   - Simpler transformations

3. **Monitor progress:**
```powershell
# Poll job status every 5 seconds
while ($true) {
    curl http://localhost:8000/api/jobs/{job_id}
    Start-Sleep -Seconds 5
}
```

---

## 🔧 Advanced Debugging

### Enable Maximum Logging

```env
# .env file
DEBUG=true
LOG_LEVEL=DEBUG
```

Then restart the server:
```powershell
uvicorn app.main:app --reload --log-level debug
```

### Trace the Full Pipeline

```python
# Add this to test the pipeline manually
from app.config import get_settings
from app.clients.llm_client import LLMClient
from app.models import VideoRequest
from app.services.text_parser import parse_description_to_plan
from app.services.scene_planner import prepare_plan_for_manim
from app.services.manim_renderer import render_animation_plan

settings = get_settings()
llm_client = LLMClient(settings)

request = VideoRequest(
    description="Show a simple circle",
    duration_seconds=10
)

# Step 1: Parse
plan = parse_description_to_plan(request, llm_client)
print("Plan:", plan)

# Step 2: Prepare
prepared = prepare_plan_for_manim(plan)
print("Prepared:", prepared)

# Step 3: Render
output_path = "output/videos/test.mp4"
result = render_animation_plan(prepared, output_path, settings)
print("Rendered:", result)
```

### Inspect Job Store

```python
from app.storage import jobs_store

# List all jobs
jobs = jobs_store.list_all_jobs()
for job in jobs:
    print(f"{job.job_id}: {job.status} ({job.progress:.0%})")

# Get specific job
job = jobs_store.get_job("job_id_here")
print(job.model_dump_json(indent=2))
```

### Test Manim Programmatically

```python
from manim import *

class QuickTest(Scene):
    def construct(self):
        circle = Circle()
        self.play(Create(circle))
        self.wait()

# Run this
# manim -pql test.py QuickTest
```

---

## 📊 Monitoring Job Progress

### Poll Job Status Script

```powershell
# poll_job.ps1
param($JobId)

while ($true) {
    $response = curl -s "http://localhost:8000/api/jobs/$JobId" | ConvertFrom-Json
    
    Write-Host "[$($response.status)] $($response.progress * 100)% - $($response.message)"
    
    if ($response.status -eq "COMPLETED" -or $response.status -eq "FAILED") {
        break
    }
    
    Start-Sleep -Seconds 2
}
```

Usage:
```powershell
.\poll_job.ps1 -JobId "550e8400-e29b-41d4-a716-446655440000"
```

---

## 🧪 Testing Checklist

Before reporting a bug, verify:

- [ ] Python 3.11+ is installed
- [ ] Virtual environment is activated
- [ ] All dependencies are installed (`pip list`)
- [ ] Manim is accessible (`manim --version`)
- [ ] FFmpeg is installed (`ffmpeg -version`)
- [ ] Output directories exist and are writable
- [ ] `.env` file is properly configured
- [ ] Server starts without errors
- [ ] Health check endpoint responds
- [ ] Simple test job completes

---

## 📞 Getting Help

1. **Check logs** - most issues are explained in console output
2. **Enable DEBUG mode** - see detailed execution traces
3. **Test components individually** - isolate the problem
4. **Review error_details** - jobs store full stack traces
5. **Verify prerequisites** - ensure Manim, FFmpeg, LaTeX are working

---

## 🎓 For Hackathon Presentation

If demonstrating in a hackathon:

1. **Pre-generate test videos** as backup
2. **Use low_quality** for faster demos
3. **Have example requests** ready to copy-paste
4. **Show the Swagger UI** for interactive API exploration
5. **Prepare fallback demos** if network/LLM is unavailable

Sample demo flow:
```powershell
# 1. Start server
uvicorn app.main:app

# 2. Health check
curl http://localhost:8000/api/health

# 3. Submit simple job
curl -X POST http://localhost:8000/api/generate-video -H "Content-Type: application/json" -d '{\"description\":\"Show a blue circle\",\"duration_seconds\":10}'

# 4. Check status (use returned job_id)
curl http://localhost:8000/api/jobs/{job_id}

# 5. Download video when ready
# Open in browser: http://localhost:8000/api/videos/{job_id}.mp4
```

---

**Still stuck? Double-check the README.md for setup instructions!**

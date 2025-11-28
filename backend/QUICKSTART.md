# Quick Reference Card 🚀

## 📦 Installation (First Time)

```powershell
# Run the setup script
.\setup.ps1

# OR manually:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

## ▶️ Start Server

```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Run server
uvicorn app.main:app --reload

# Server runs at: http://localhost:8000
# Docs at: http://localhost:8000/docs
```

## 🎬 Create Animation (3 Steps)

### 1. Create Job
```powershell
curl -X POST "http://localhost:8000/api/generate-video" `
  -H "Content-Type: application/json" `
  -d '{
    "description": "Show a sine wave with amplitude labeled",
    "duration_seconds": 30
  }'

# Returns: {"job_id": "abc-123", "status": "PENDING", ...}
```

### 2. Check Status
```powershell
curl "http://localhost:8000/api/jobs/abc-123"

# Returns: {"status": "PROCESSING", "progress": 0.5, ...}
```

### 3. Download Video
```powershell
# When status is "COMPLETED"
curl -O "http://localhost:8000/api/videos/abc-123.mp4"
```

## 🧪 Run Tests

```powershell
pytest                    # All tests
pytest -v                 # Verbose
pytest tests/test_text_parser.py  # Specific file
```

## 🔧 Common Commands

```powershell
# Health check
curl http://localhost:8000/api/health

# List all jobs
curl http://localhost:8000/api/jobs

# View API docs
start http://localhost:8000/docs

# Check Manim version
manim --version

# Check FFmpeg
ffmpeg -version
```

## 📝 Example Descriptions

**Math:**
- "Show a sine wave with labeled amplitude and period"
- "Plot y = x squared and show the parabola"
- "Demonstrate Pythagoras theorem with a right triangle"

**Geometry:**
- "Draw a circle and animate its radius"
- "Show vector addition using two arrows"

**Algorithms:**
- "Visualize bubble sort with colored bars"

## ⚙️ Configuration (.env)

```env
# Quality (low_quality, medium_quality, high_quality)
MANIM_QUALITY=medium_quality

# Output directory
OUTPUT_DIR=./output

# Debug mode
DEBUG=true
```

## 🐛 Troubleshooting

**Server won't start?**
- Check venv is activated
- Run: `pip install -r requirements.txt`

**Job stuck?**
- Check logs in terminal
- Set `DEBUG=true` in .env
- Verify FFmpeg installed: `ffmpeg -version`

**Video not found?**
- Wait for status = "COMPLETED"
- Check `output/videos/` folder

**Slow rendering?**
- Use `MANIM_QUALITY=low_quality`
- Reduce duration_seconds

## 📚 Documentation Files

- **README.md** - Full setup guide
- **DEBUG.md** - Troubleshooting
- **API_EXAMPLES.md** - Code examples
- **PROJECT_STRUCTURE.md** - Architecture overview

## 🎯 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Health check |
| POST | `/api/generate-video` | Create job |
| GET | `/api/jobs/{id}` | Check status |
| GET | `/api/videos/{file}` | Download video |
| GET | `/docs` | Swagger UI |

## 🔄 Typical Workflow

```
1. Start server
2. POST to create job → get job_id
3. Poll GET /api/jobs/{job_id} every 5s
4. When status = "COMPLETED", download video
5. Repeat for more animations!
```

## 💡 Tips

- Start with simple descriptions (circles, basic shapes)
- Use low_quality for testing
- Each render takes 1-5 minutes (medium quality)
- Check progress via job status polling
- Videos saved to `output/videos/`

## 🎓 For Presentations

1. Have pre-rendered videos as backup
2. Use low_quality for live demos
3. Show the Swagger UI (impressive!)
4. Prepare 2-3 example requests to copy-paste
5. Highlight the fallback system (works without LLM!)

---

**Need help? Check DEBUG.md or README.md**

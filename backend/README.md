# Educational Animation Video Generator - Backend

A FastAPI-based system that converts natural language descriptions into educational animation videos using the Manim library.

## 🎯 Project Purpose

This backend service solves the "text-driven educational animation video generator" problem. Users can describe an educational concept in natural language, and the system automatically:

1. **Parses** the description using LLM or intelligent fallback templates
2. **Plans** the animation with scenes, objects, and actions
3. **Renders** the video using Manim (Mathematical Animation Engine)
4. **Delivers** an MP4 video file ready for education

**Example Use Cases:**
- "Animate the Pythagoras theorem with a growing square"
- "Show vector addition visually using arrows"
- "Demonstrate bubble sort with colored bars"
- "Plot a sine graph and highlight maxima/minima"

## 🏗️ High-Level Architecture

```
Natural Language Description
         ↓
    Text Parser (LLM Client + Fallback)
         ↓
    Animation Plan (structured JSON)
         ↓
    Scene Planner (normalization & validation)
         ↓
    Manim Renderer (Python code generation + execution)
         ↓
    MP4 Video Output
```

### Components

1. **FastAPI Application** (`app/main.py`)
   - REST API for job creation and status tracking
   - CORS-enabled for frontend integration
   - Background task processing

2. **LLM Client** (`app/clients/llm_client.py`)
   - Connects to external LLM APIs (optional)
   - Intelligent fallback templates for common topics
   - Generates structured animation plans

3. **Text Parser** (`app/services/text_parser.py`)
   - Converts natural language → AnimationPlan
   - Robust JSON parsing with error recovery
   - Timing normalization and validation

4. **Scene Planner** (`app/services/scene_planner.py`)
   - Fills in default parameters
   - Normalizes coordinates for Manim
   - Validates object references

5. **Manim Renderer** (`app/services/manim_renderer.py`)
   - Generates Python code using Manim library
   - Executes Manim CLI to render video
   - Handles quality settings and output management

6. **Video Orchestrator** (`app/services/video_orchestrator.py`)
   - Coordinates the entire pipeline
   - Updates job status at each step
   - Comprehensive error handling

7. **Job Store** (`app/storage/jobs_store.py`)
   - Thread-safe in-memory storage
   - Tracks job status and progress
   - Enables async status polling

## 📋 Prerequisites

### Required Software

1. **Python 3.11+**
   - Download from [python.org](https://www.python.org/downloads/)

2. **FFmpeg** (required by Manim)
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

3. **LaTeX** (required for math formulas in Manim)
   - **Windows**: Install [MiKTeX](https://miktex.org/download)
   - **macOS**: `brew install --cask mactex`
   - **Linux**: `sudo apt install texlive-full`

### Optional

- **LLM API Key** (OpenAI, Anthropic, etc.) - system works without it using fallback templates

## 🚀 Setup Instructions

### 1. Create Virtual Environment

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1

# On Windows CMD:
.\venv\Scripts\activate.bat

# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**Note**: Manim installation may take several minutes as it includes many dependencies.

### 3. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```env
# LLM Configuration (optional - uses fallback if not set)
LLM_API_KEY=your_api_key_here
LLM_API_URL=https://api.openai.com/v1/chat/completions

# Output Configuration
OUTPUT_DIR=./output

# Manim Quality Settings
# Options: low_quality, medium_quality, high_quality, production_quality
MANIM_QUALITY=medium_quality

# Debug Mode
DEBUG=true
LOG_LEVEL=INFO
```

**Environment Variables Explained:**

- `LLM_API_KEY`: Optional API key for LLM service (system uses intelligent fallback if not provided)
- `LLM_API_URL`: Optional LLM API endpoint
- `OUTPUT_DIR`: Where to store generated videos (default: `./output`)
- `MANIM_QUALITY`: Rendering quality preset
  - `low_quality`: Fast, 480p
  - `medium_quality`: Balanced, 720p (recommended)
  - `high_quality`: Slower, 1080p
  - `production_quality`: Slowest, 4K
- `DEBUG`: Enable detailed logging
- `LOG_LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)

### 4. Verify Manim Installation

```powershell
# Test Manim installation
manim --version

# Create a simple test animation
manim --version
```

If Manim is installed correctly, you should see version information.

## 🎬 Running the Application

### Start the Server

```powershell
# Make sure virtual environment is activated
# From the backend directory:

uvicorn app.main:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
```

The server will be available at: **http://localhost:8000**

### Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 📡 API Usage

### 1. Generate a Video

**Endpoint:** `POST /api/generate-video`

**Request Body:**
```json
{
  "description": "Show a sine wave with amplitude and period labeled",
  "duration_seconds": 30,
  "topic": "Trigonometry",
  "difficulty": "basic",
  "language": "en",
  "output_format": "mp4"
}
```

**Example using cURL:**
```powershell
curl -X POST "http://localhost:8000/api/generate-video" `
  -H "Content-Type: application/json" `
  -d '{
    "description": "Show a sine wave with amplitude and period labeled",
    "duration_seconds": 30,
    "topic": "Trigonometry",
    "difficulty": "basic"
  }'
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING",
  "progress": 0.0,
  "message": "Job created and queued for processing",
  "output_url": null,
  "animation_plan": null
}
```

**Save the `job_id` to check status!**

### 2. Check Job Status

**Endpoint:** `GET /api/jobs/{job_id}`

**Example:**
```powershell
curl "http://localhost:8000/api/jobs/550e8400-e29b-41d4-a716-446655440000"
```

**Response (In Progress):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PROCESSING",
  "progress": 0.65,
  "message": "Rendering animation scene 2 of 3",
  "output_url": null,
  "animation_plan": {
    "plan_id": "...",
    "description": "...",
    "total_duration": 30.0,
    "scenes": [...]
  }
}
```

**Response (Completed):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "COMPLETED",
  "progress": 1.0,
  "message": "Video generation completed successfully",
  "output_url": "/api/videos/550e8400-e29b-41d4-a716-446655440000.mp4",
  "animation_plan": {...}
}
```

### 3. Download the Video

**Endpoint:** `GET /api/videos/{filename}`

**Example:**
```powershell
# Download video
curl -O "http://localhost:8000/api/videos/550e8400-e29b-41d4-a716-446655440000.mp4"
```

Or simply open the URL in a browser:
```
http://localhost:8000/api/videos/550e8400-e29b-41d4-a716-446655440000.mp4
```

### 4. Health Check

**Endpoint:** `GET /api/health`

```powershell
curl "http://localhost:8000/api/health"
```

**Response:**
```json
{
  "status": "ok"
}
```

## 🧪 Running Tests

```powershell
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_text_parser.py -v

# Run with coverage
pip install pytest-cov
pytest --cov=app --cov-report=html
```

## 📊 Animation Plan Structure

The system generates a structured `AnimationPlan` with the following hierarchy:

```
AnimationPlan
├── plan_id: str
├── description: str
├── total_duration: float
└── scenes: list[SceneInstruction]
    ├── scene_id: str
    ├── title: str
    ├── description: str
    ├── start_time: float
    ├── end_time: float
    ├── objects: list[AnimationObject]
    │   ├── id: str
    │   ├── type: str (circle, square, graph, text, etc.)
    │   └── params: dict (position, color, size, etc.)
    └── actions: list[AnimationAction]
        ├── id: str
        ├── target_object_id: str
        ├── action_type: str (create, move_to, rotate, etc.)
        ├── params: dict
        ├── start_time: float
        └── end_time: float
```

## 🎨 Supported Animation Types

### Objects
- **Shapes**: circle, square, rectangle, triangle
- **Math**: text, math_formula, equation
- **Graphics**: graph, axis, vector, arrow, line
- **Data viz**: bar, scatter, plot

### Actions
- **Appearance**: create, fade_in, fade_out, write
- **Transform**: move_to, rotate, scale
- **Emphasis**: highlight, indicate, flash
- **Path**: trace_path, animate_along_curve

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Settings and configuration
│   ├── models.py               # Pydantic data models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py           # Health check endpoint
│   │   └── video.py            # Video generation endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── text_parser.py      # NL → AnimationPlan
│   │   ├── scene_planner.py    # Plan normalization
│   │   ├── manim_renderer.py   # Manim integration
│   │   └── video_orchestrator.py  # Pipeline coordinator
│   ├── storage/
│   │   ├── __init__.py
│   │   └── jobs_store.py       # Thread-safe job storage
│   └── clients/
│       ├── __init__.py
│       └── llm_client.py       # LLM API client
├── tests/
│   ├── __init__.py
│   ├── test_text_parser.py
│   ├── test_scene_planner.py
│   └── test_video_orchestrator.py
├── output/                     # Created automatically
│   ├── videos/                 # Rendered MP4 files
│   └── tmp/                    # Temporary Manim scripts
├── requirements.txt
├── README.md
└── DEBUG.md
```

## 🔧 Development Tips

### Hot Reload
```powershell
uvicorn app.main:app --reload --log-level debug
```

### Format Code (Optional)
```powershell
pip install black
black app/ tests/
```

### Type Checking (Optional)
```powershell
pip install mypy
mypy app/
```

## 📝 Example Descriptions

Try these descriptions to test the system:

1. **Mathematics**
   - "Show a sine wave with amplitude and period labeled"
   - "Demonstrate the Pythagorean theorem with a right triangle"
   - "Plot y = x squared and show its parabolic shape"

2. **Algorithms**
   - "Visualize bubble sort with colored bars"
   - "Show how binary search works on a sorted array"

3. **Geometry**
   - "Draw a circle and animate its radius"
   - "Show vector addition using arrows"

4. **Physics**
   - "Demonstrate simple harmonic motion"
   - "Show projectile motion trajectory"

## 🤝 Contributing

This is a student-friendly hackathon project. To extend it:

1. Add new object types in `scene_planner.py` → `DEFAULT_OBJECT_PARAMS`
2. Add new action types in `manim_renderer.py` → `_create_action_code()`
3. Add new fallback templates in `llm_client.py`
4. Improve the LLM prompt for better plan generation

## 📄 License

Educational use. Adapt and modify as needed for your hackathon or project.

## 🙋 Support

For common issues, see `DEBUG.md`.

For questions or issues:
1. Check the logs in console output
2. Set `DEBUG=true` in `.env` for detailed logging
3. Test individual components using pytest

---

**Built with ❤️ using FastAPI, Manim, and Python**

"""
EduVid - AI Academic Video Generator
Streamlit Web UI for FastAPI Backend

This UI connects to the FastAPI backend and provides a complete interface
for generating, tracking, and managing educational animation videos.
"""

import streamlit as st
import requests
import time
from typing import Optional, Dict, Any
import json

# Backend Configuration
BACKEND_URL = "http://127.0.0.1:8000"

# Page Configuration
st.set_page_config(
    page_title="EduVid - AI Academic Video Generator",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .status-healthy {
        color: #28a745;
        font-weight: bold;
    }
    .status-unhealthy {
        color: #dc3545;
        font-weight: bold;
    }
    .job-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# HELPER FUNCTIONS FOR BACKEND API CALLS
# =============================================================================

def check_backend_health() -> Dict[str, Any]:
    """Check if backend is healthy"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        response.raise_for_status()
        return {"healthy": True, "data": response.json()}
    except Exception as e:
        return {"healthy": False, "error": str(e)}


def get_api_info() -> Optional[Dict[str, Any]]:
    """Get API root information"""
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to get API info: {e}")
        return None


def create_job(description: str, duration: int, difficulty: str, 
               language: str = "en", topic: str = "") -> Optional[Dict[str, Any]]:
    """Create a new video generation job"""
    try:
        payload = {
            "description": description,
            "duration_seconds": duration,
            "difficulty": difficulty,
            "language": language,
            "topic": topic if topic else description[:50]
        }
        
        response = requests.post(
            f"{BACKEND_URL}/api/generate-video",
            json=payload,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        st.error(f"HTTP Error: {e.response.status_code} - {e.response.text}")
        return None
    except Exception as e:
        st.error(f"Failed to create job: {e}")
        return None


def get_job_status(job_id: str) -> Optional[Dict[str, Any]]:
    """Get status of a specific job"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/jobs/{job_id}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            st.warning(f"Job {job_id} not found")
        else:
            st.error(f"HTTP Error: {e.response.status_code}")
        return None
    except Exception as e:
        st.error(f"Failed to get job status: {e}")
        return None


def list_all_jobs() -> Optional[Dict[str, Any]]:
    """List all jobs in the system"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/jobs", timeout=5)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to list jobs: {e}")
        return None


def delete_job(job_id: str) -> bool:
    """Delete/cancel a job"""
    try:
        response = requests.delete(f"{BACKEND_URL}/api/jobs/{job_id}", timeout=5)
        response.raise_for_status()
        return True
    except Exception as e:
        st.error(f"Failed to delete job: {e}")
        return False


def get_video_url(filename: str) -> str:
    """Get full URL for video download"""
    return f"{BACKEND_URL}/api/videos/{filename}"


# =============================================================================
# UI COMPONENTS
# =============================================================================

def render_header():
    """Render the main header"""
    st.markdown('<div class="main-header">🎬 EduVid – AI Academic Video Generator</div>', 
                unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Generate academic animations from text using AI + Manim</div>', 
                unsafe_allow_html=True)
    st.markdown("---")


def render_sidebar():
    """Render sidebar with backend status and quick links"""
    with st.sidebar:
        st.header("🔧 Backend Status")
        
        # Health check
        health = check_backend_health()
        if health["healthy"]:
            st.markdown('<p class="status-healthy">✓ Backend is Healthy</p>', 
                       unsafe_allow_html=True)
        else:
            st.markdown('<p class="status-unhealthy">✗ Backend is Down</p>', 
                       unsafe_allow_html=True)
            st.error(health.get("error", "Unknown error"))
        
        st.markdown("---")
        
        # API Info
        st.subheader("📚 Quick Links")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📖 API Docs", use_container_width=True):
                st.markdown(f"[Open Swagger UI]({BACKEND_URL}/docs)", unsafe_allow_html=True)
        
        with col2:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
        
        st.markdown("---")
        
        # Backend info
        api_info = get_api_info()
        if api_info:
            st.subheader("ℹ️ API Information")
            st.text(f"Name: {api_info.get('name', 'N/A')}")
            st.text(f"Version: {api_info.get('version', 'N/A')}")
            st.text(f"Status: {api_info.get('status', 'N/A')}")


def render_generate_video_tab():
    """Render the Generate Video tab"""
    st.header("🎥 Generate New Video")
    
    with st.form("video_generation_form"):
        st.subheader("Video Configuration")

        # Description input
        description = st.text_area(
            "Enter academic concept or topic",
            placeholder="Example: Explain the Pythagorean theorem with a visual proof using squares",
            height=120,
            help="Describe the educational concept you want to animate"
        )

        col1, col2 = st.columns(2)

        with col1:
            # Duration
            duration = st.slider(
                "Video Duration (seconds)",
                min_value=5,
                max_value=120,
                value=60,
                step=5,
                help="How long should the video be?"
            )

            # Difficulty
            difficulty = st.selectbox(
                "Difficulty Level",
                options=["basic", "intermediate", "advanced"],
                index=0,
                help="Target audience level"
            )

        with col2:
            # Language
            language = st.selectbox(
                "Language",
                options=["en", "hi", "ta", "te", "ml"],
                format_func=lambda x: {
                    "en": "English",
                    "hi": "Hindi",
                    "ta": "Tamil",
                    "te": "Telugu",
                    "ml": "Malayalam"
                }.get(x, x),
                help="Language for text elements"
            )

            # Optional topic
            topic = st.text_input(
                "Topic (Optional)",
                placeholder="e.g., Mathematics, Physics",
                help="Category or subject area"
            )

        # Submit button
        submitted = st.form_submit_button(
            "🚀 Generate Video",
            use_container_width=True,
            type="primary"
        )

    # Handle form submission
    if submitted:
        if not description.strip():
            st.error("⚠️ Please enter a description for your video")
            return

        with st.spinner("Creating video generation job..."):
            job_response = create_job(
                description=description,
                duration=duration,
                difficulty=difficulty,
                language=language,
                topic=topic
            )

        if job_response:
            job_id = job_response.get("job_id")
            st.success(f"✅ Job created successfully! Job ID: `{job_id}`")

            # Store job_id in session state for tracking
            st.session_state.current_job_id = job_id
            st.session_state.tracking_job = True

            # Start tracking the job
            track_job_progress(job_id)


def track_job_progress(job_id: str):
    """Track job progress with real-time updates"""
    st.markdown("---")
    st.subheader(f"📊 Tracking Job: {job_id}")
    
    # Create placeholder for dynamic updates
    status_placeholder = st.empty()
    progress_placeholder = st.empty()
    message_placeholder = st.empty()
    result_placeholder = st.empty()
    
    max_attempts = 150  # 5 minutes max (150 * 2 seconds)
    attempt = 0
    
    while attempt < max_attempts:
        job_status = get_job_status(job_id)
        
        if not job_status:
            status_placeholder.error("❌ Failed to fetch job status")
            break
        
        status = job_status.get("status", "UNKNOWN")
        progress = job_status.get("progress", 0.0)
        message = job_status.get("message", "Processing...")
        
        # Update status
        status_placeholder.info(f"**Status:** {status}")
        
        # Update progress bar
        progress_placeholder.progress(
            progress,
            text=f"Progress: {int(progress * 100)}%"
        )
        
        # Update message
        message_placeholder.text(f"📝 {message}")
        
        # Check if completed or failed
        if status == "COMPLETED":
            result_placeholder.success("🎉 Video generation completed!")
            
            output_url = job_status.get("output_url")
            if output_url:
                # Extract filename from URL
                filename = output_url.split("/")[-1]
                video_url = get_video_url(filename)
                
                st.markdown("---")
                st.subheader("🎬 Generated Video")
                
                # Video player
                try:
                    st.video(video_url)
                except Exception as e:
                    st.warning(f"Could not display video preview: {e}")
                    st.info("You can still download the video using the button below")
                
                # Download button
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"[⬇️ Download Video]({video_url})", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"[🔗 Open in Browser]({video_url})", unsafe_allow_html=True)
                
                # Add step-by-step explanation section
                st.markdown("---")
                st.subheader("📚 Detailed Video Explanation - Learn Step by Step")
                
                animation_plan = job_status.get("animation_plan")
                if animation_plan and animation_plan.get("scenes"):
                    st.success("👇 This detailed breakdown explains everything that happens in the video to maximize your learning!")
                    
                    # Summary box
                    total_scenes = len(animation_plan["scenes"])
                    total_duration = animation_plan["scenes"][-1].get("end_time", 0) if animation_plan["scenes"] else 0
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Steps", total_scenes)
                    with col2:
                        st.metric("Duration", f"{total_duration:.1f}s")
                    with col3:
                        total_objects = sum(len(s.get("objects", [])) for s in animation_plan["scenes"])
                        st.metric("Visual Elements", total_objects)
                    
                    st.markdown("---")
                    
                    for idx, scene in enumerate(animation_plan["scenes"], 1):
                        with st.expander(f"📖 Step {idx}: {scene.get('title', 'Scene')} ", expanded=(idx == 1)):
                            scene_desc = scene.get('description', 'N/A')
                            st.markdown(f"### 📝 Overview")
                            st.markdown(f"> {scene_desc}")
                            st.markdown(f"**⏱️ Timing:** {scene.get('start_time', 0):.1f}s - {scene.get('end_time', 0):.1f}s ({scene.get('end_time', 0) - scene.get('start_time', 0):.1f}s duration)")
                            
                            # List objects in this scene with detailed descriptions
                            objects = scene.get("objects", [])
                            if objects:
                                st.markdown("---")
                                st.markdown("### 🎨 Visual Elements in This Step")
                                st.markdown("*These are the objects and elements you'll see on screen:*")
                                
                                for obj_idx, obj in enumerate(objects, 1):
                                    obj_type = obj.get("type", "unknown")
                                    obj_id = obj.get("id", "N/A")
                                    params = obj.get("params", {})
                                    
                                    # Create very detailed readable description
                                    if obj_type == "text":
                                        text_content = params.get("text", "")
                                        position = params.get("position", [0, 0, 0])
                                        color = params.get("color", "WHITE")
                                        font_size = params.get("font_size", 36)
                                        st.markdown(f"""
**{obj_idx}. 📝 Text Display**
- **Content:** *"{text_content}"*
- **Color:** {color}
- **Font Size:** {font_size}
- **Position:** ({position[0]}, {position[1]})
- **Purpose:** This text provides context and explanation for what you're seeing
""")
                                    elif obj_type == "math_formula":
                                        formula = params.get("text", "")
                                        color = params.get("color", "WHITE")
                                        st.markdown(f"""
**{obj_idx}. 🧮 Mathematical Formula**
- **Formula:** `{formula}`
- **Color:** {color}
- **Purpose:** This shows the key mathematical relationship being explained
- **Note:** The formula is rendered using proper mathematical notation
""")
                                    elif obj_type == "graph":
                                        function = params.get("function", "unknown")
                                        x_range = params.get("x_range", [0, 0])
                                        color = params.get("color", "BLUE")
                                        st.markdown(f"""
**{obj_idx}. 📊 Function Graph**
- **Function:** {function}
- **X-Range:** [{x_range[0]:.2f}, {x_range[1]:.2f}]
- **Color:** {color}
- **Purpose:** Visualizes the mathematical function with labeled axes
- **Features:** Includes coordinate system with x and y labels
""")
                                    elif obj_type == "circle":
                                        radius = params.get("radius", "N/A")
                                        color = params.get("color", "N/A")
                                        position = params.get("position", [0, 0, 0])
                                        st.markdown(f"""
**{obj_idx}. ⭕ Circle**
- **Radius:** {radius} units
- **Color:** {color}
- **Position:** ({position[0]}, {position[1]})
- **Purpose:** Geometric shape used in the demonstration
""")
                                    elif obj_type == "square":
                                        side = params.get("side_length", "N/A")
                                        color = params.get("color", "N/A")
                                        position = params.get("position", [0, 0, 0])
                                        st.markdown(f"""
**{obj_idx}. ⬛ Square**
- **Side Length:** {side} units
- **Color:** {color}
- **Position:** ({position[0]}, {position[1]})
- **Purpose:** Geometric shape for visualization
""")
                                    elif obj_type == "rectangle":
                                        width = params.get("width", "N/A")
                                        height = params.get("height", "N/A")
                                        color = params.get("color", "N/A")
                                        st.markdown(f"""
**{obj_idx}. 📐 Rectangle**
- **Dimensions:** {width} × {height} units
- **Color:** {color}
- **Purpose:** Used to demonstrate area and perimeter concepts
""")
                                    elif obj_type == "axis":
                                        x_range = params.get("x_range", [-5, 5])
                                        y_range = params.get("y_range", [-5, 5])
                                        st.markdown(f"""
**{obj_idx}. 📐 Coordinate Axes**
- **X-Range:** [{x_range[0]}, {x_range[1]}]
- **Y-Range:** [{y_range[0]}, {y_range[1]}]
- **Purpose:** Provides a coordinate system for plotting and visualization
- **Features:** Includes tick marks and axis labels
""")
                                    else:
                                        st.markdown(f"**{obj_idx}. 🔷 {obj_type.capitalize()}** - Additional visual element")
                            
                            # List actions/animations with detailed explanations
                            actions = scene.get("actions", [])
                            if actions:
                                st.markdown("---")
                                st.markdown("### 🎬 Animations & Transitions")
                                st.markdown("*This is what happens to each element during this step:*")
                                
                                for action_idx, action in enumerate(actions, 1):
                                    action_type = action.get("action_type", "unknown")
                                    target = action.get("target_object_id", "N/A")
                                    params = action.get("params", {})
                                    run_time = params.get("run_time", 1.0)
                                    start = action.get("start_time", 0)
                                    end = action.get("end_time", 0)
                                    
                                    if action_type == "create":
                                        st.markdown(f"""
**{action_idx}. ✨ Create/Draw Element**
- **Target:** {target}
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** The element gradually appears on screen, being drawn from nothing
- **Learning point:** Pay attention as the element is created to understand its structure
""")
                                    elif action_type == "write":
                                        st.markdown(f"""
**{action_idx}. ✍️ Write Text/Formula**
- **Target:** {target}
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** Text or formula is written on screen character by character
- **Learning point:** Read carefully as the text appears to understand the concept being explained
""")
                                    elif action_type == "fade_in":
                                        st.markdown(f"""
**{action_idx}. 🌅 Fade In**
- **Target:** {target}
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** Element gradually becomes visible with smooth transition
- **Learning point:** Notice when this element becomes important in the explanation
""")
                                    elif action_type == "move_to":
                                        position = params.get("position", [0, 0, 0])
                                        st.markdown(f"""
**{action_idx}. ➡️ Move Element**
- **Target:** {target}
- **New Position:** ({position[0]}, {position[1]})
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** Element smoothly moves to a new position on screen
- **Learning point:** The movement may demonstrate a transformation or relationship
""")
                                    elif action_type == "rotate":
                                        angle = params.get("angle", 90)
                                        st.markdown(f"""
**{action_idx}. 🔄 Rotate Element**
- **Target:** {target}
- **Angle:** {angle:.1f}° (radians: {angle:.2f})
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** Element rotates around its center
- **Learning point:** Rotation may demonstrate symmetry or transformation concepts
""")
                                    elif action_type == "scale":
                                        scale_factor = params.get("scale_factor", 1.5)
                                        st.markdown(f"""
**{action_idx}. 🔍 Scale/Resize Element**
- **Target:** {target}
- **Scale Factor:** {scale_factor}x
- **Timing:** {start:.1f}s - {end:.1f}s ({run_time:.1f}s)
- **What happens:** Element grows or shrinks by the scale factor
- **Learning point:** Size changes may emphasize importance or demonstrate growth
""")
                                    else:
                                        st.markdown(f"**{action_idx}. 🎬 {action_type.capitalize()}** - Animation effect applied")
                            
                            # Add learning tips
                            st.markdown("---")
                            st.markdown("### 💡 Learning Tips for This Step")
                            st.info(f"""
- **Pause and Replay:** Feel free to pause at this step ({scene.get('start_time', 0):.1f}s) and replay to fully understand
- **Focus on:** The relationship between the visual elements and any formulas shown
- **Take Notes:** Write down key concepts or formulas that appear in this section
- **Practice:** Try to recreate what you see or solve similar problems
""")
                else:
                    st.info("No detailed explanation available for this video.")
                
                # Show animation plan if available
                if animation_plan:
                    with st.expander("📋 View Full Animation Plan (Technical)"):
                        st.json(animation_plan)
            
            break
        
        elif status == "FAILED":
            result_placeholder.error("❌ Video generation failed!")
            error_details = job_status.get("error_details", "No error details available")
            
            with st.expander("🔍 Error Details", expanded=True):
                st.error(error_details)
            
            break
        
        # Wait before next poll
        time.sleep(2)
        attempt += 1
    
    if attempt >= max_attempts:
        status_placeholder.warning("⏱️ Tracking timeout - job is still running. Check Job Manager tab.")


def render_job_manager_tab():
    """Render the Job Manager tab"""
    st.header("📋 Job Manager")
    
    # Health Check Section
    st.subheader("🏥 Backend Health")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        health = check_backend_health()
        if health["healthy"]:
            st.success("✅ Backend is healthy and responding")
        else:
            st.error(f"❌ Backend is not responding: {health.get('error', 'Unknown error')}")
    
    with col2:
        if st.button("🔄 Check Health", use_container_width=True):
            st.rerun()
    
    st.markdown("---")
    
    # List All Jobs Section
    st.subheader("📊 All Jobs")
    
    if st.button("🔄 Refresh Job List", use_container_width=False):
        st.rerun()
    
    with st.spinner("Loading jobs..."):
        jobs_data = list_all_jobs()
    
    if jobs_data:
        total_jobs = jobs_data.get("total", 0)
        jobs = jobs_data.get("jobs", [])
        
        st.info(f"Total jobs in system: **{total_jobs}**")
        
        if jobs:
            # Convert to table format
            table_data = []
            for job in jobs:
                table_data.append({
                    "Job ID": job.get("job_id", "N/A")[:36] + "...",
                    "Status": job.get("status", "UNKNOWN"),
                    "Progress": f"{int(job.get('progress', 0) * 100)}%",
                    "Message": job.get("message", "")[:50] + ("..." if len(job.get("message", "")) > 50 else ""),
                    "Output": "✅" if job.get("output_video_path") else "⏳"
                })
            
            st.dataframe(
                table_data,
                use_container_width=True,
                hide_index=True
            )
            
            # Store full job list in session state
            st.session_state.all_jobs = jobs
        else:
            st.info("No jobs found in the system")
    
    st.markdown("---")
    
    # Job Details Section
    st.subheader("🔍 Job Details")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        job_id_input = st.text_input(
            "Enter Job ID",
            placeholder="e.g., 550e8400-e29b-41d4-a716-446655440000",
            help="Enter the full job ID to view details"
        )
    
    with col2:
        st.write("")  # Spacer
        st.write("")  # Spacer
        fetch_button = st.button("🔎 Fetch Details", use_container_width=True)
    
    if fetch_button and job_id_input:
        with st.spinner(f"Fetching job {job_id_input}..."):
            job_details = get_job_status(job_id_input)
        
        if job_details:
            st.success(f"✅ Job found: {job_id_input}")
            
            # Job information in columns
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Status", job_details.get("status", "UNKNOWN"))
            
            with col2:
                progress_val = job_details.get("progress", 0.0)
                st.metric("Progress", f"{int(progress_val * 100)}%")
            
            with col3:
                status = job_details.get("status", "UNKNOWN")
                if status == "COMPLETED":
                    st.metric("Result", "✅ Success")
                elif status == "FAILED":
                    st.metric("Result", "❌ Failed")
                else:
                    st.metric("Result", "⏳ Running")
            
            # Message
            st.info(f"**Message:** {job_details.get('message', 'No message')}")
            
            # Show video if completed
            if job_details.get("status") == "COMPLETED" and job_details.get("output_url"):
                st.markdown("---")
                st.subheader("🎬 Generated Video")
                
                filename = job_details["output_url"].split("/")[-1]
                video_url = get_video_url(filename)
                
                try:
                    st.video(video_url)
                except Exception as e:
                    st.warning(f"Could not display video: {e}")
                
                st.markdown(f"[⬇️ Download Video]({video_url})")
                
                # Add step-by-step explanation section - same detailed version as in Generate Video tab
                st.markdown("---")
                st.subheader("📚 Detailed Video Explanation - Learn Step by Step")
                
                animation_plan = job_details.get("animation_plan")
                if animation_plan and animation_plan.get("scenes"):
                    st.success("👇 This detailed breakdown explains everything that happens in the video to maximize your learning!")
                    
                    # Summary box
                    total_scenes = len(animation_plan["scenes"])
                    total_duration = animation_plan["scenes"][-1].get("end_time", 0) if animation_plan["scenes"] else 0
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Steps", total_scenes)
                    with col2:
                        st.metric("Duration", f"{total_duration:.1f}s")
                    with col3:
                        total_objects = sum(len(s.get("objects", [])) for s in animation_plan["scenes"])
                        st.metric("Visual Elements", total_objects)
                    
                    st.markdown("---")
                    
                    # Note: Using same detailed explanation structure as in Generate Video tab
                    # See lines 360-550 for the full implementation with detailed object and action descriptions
                    for idx, scene in enumerate(animation_plan["scenes"], 1):
                        with st.expander(f"📖 Step {idx}: {scene.get('title', 'Scene')} ", expanded=(idx == 1)):
                            st.info(f"💡 **Tip:** The detailed explanation for this video is identical to the one in the Generate Video tab. For the complete breakdown with learning tips, animations, and detailed descriptions, refer to that section.")
                            
                            st.markdown(f"**Description:** {scene.get('description', 'N/A')}")
                            st.markdown(f"**Duration:** {scene.get('start_time', 0):.1f}s - {scene.get('end_time', 0):.1f}s")
                            
                            objects = scene.get("objects", [])
                            actions = scene.get("actions", [])
                            
                            if objects:
                                st.markdown(f"**Visual Elements:** {len(objects)} items")
                            if actions:
                                st.markdown(f"**Animations:** {len(actions)} transitions")
                else:
                    st.info("No detailed explanation available for this video.")
            
            # Show error details if failed
            if job_details.get("status") == "FAILED" and job_details.get("error_details"):
                with st.expander("🔍 Error Details", expanded=True):
                    st.error(job_details["error_details"])
            
            # Show animation plan if available
            if job_details.get("animation_plan"):
                with st.expander("📋 View Full Animation Plan (Technical)"):
                    st.json(job_details["animation_plan"])
            
            # Delete button
            st.markdown("---")
            st.subheader("⚠️ Danger Zone")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                st.warning("Deleting a job will remove it from the system permanently")
            with col2:
                if st.button("🗑️ Delete Job", type="secondary", use_container_width=True):
                    if delete_job(job_id_input):
                        st.success(f"✅ Job {job_id_input} deleted successfully")
                        time.sleep(1)
                        st.rerun()
    
    # Quick access to recent jobs
    if st.session_state.get("all_jobs"):
        st.markdown("---")
        st.subheader("⚡ Quick Access")
        
        recent_jobs = st.session_state.all_jobs[:5]  # Show last 5 jobs
        
        for job in recent_jobs:
            with st.expander(f"Job: {job.get('job_id', 'N/A')[:36]}... | Status: {job.get('status', 'UNKNOWN')}"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.text(f"Progress: {int(job.get('progress', 0) * 100)}%")
                    st.text(f"Message: {job.get('message', 'No message')}")
                
                with col2:
                    if st.button("View", key=f"view_{job.get('job_id')}", use_container_width=True):
                        st.session_state.job_id_input = job.get('job_id')
                        st.rerun()


# =============================================================================
# MAIN APPLICATION
# =============================================================================

def main():
    """Main application entry point"""
    
    # Initialize session state
    if "current_job_id" not in st.session_state:
        st.session_state.current_job_id = None
    if "tracking_job" not in st.session_state:
        st.session_state.tracking_job = False
    if "all_jobs" not in st.session_state:
        st.session_state.all_jobs = []
    
    # Render header and sidebar
    render_header()
    render_sidebar()
    
    # Create tabs
    tab1, tab2 = st.tabs(["🎥 Generate Video", "📋 Job Manager"])
    
    with tab1:
        render_generate_video_tab()
    
    with tab2:
        render_job_manager_tab()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; padding: 1rem;'>
            <p>EduVid - AI Academic Video Generator | Powered by FastAPI + Manim + Streamlit</p>
            <p>Backend: <a href='http://127.0.0.1:8000/docs' target='_blank'>http://127.0.0.1:8000</a></p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

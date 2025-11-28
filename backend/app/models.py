"""
Pydantic models for the Educational Animation Video Generator.
Defines all data structures used across the application.
"""

from typing import Literal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Request/Response Models
# ============================================================================

class VideoRequest(BaseModel):
    """
    Request model for generating an educational animation video.
    
    Example:
        {
            "description": "Show how a sine wave forms, label amplitude and period",
            "duration_seconds": 30,
            "topic": "Sine Wave",
            "difficulty": "basic",
            "language": "en",
            "output_format": "mp4"
        }
    """
    description: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Natural language description of the animation to generate"
    )
    duration_seconds: int = Field(
        default=60,
        ge=1,
        le=600,
        description="Target duration for the video in seconds (1-600)"
    )
    topic: str | None = Field(
        default=None,
        description="Optional short topic label (e.g., 'Pythagoras Theorem')"
    )
    difficulty: Literal["basic", "intermediate", "advanced"] = Field(
        default="basic",
        description="Difficulty level of the educational content"
    )
    language: str = Field(
        default="en",
        description="Language code for text elements (default: English)"
    )
    output_format: str = Field(
        default="mp4",
        description="Output video format (mp4 recommended)"
    )


# ============================================================================
# Animation Plan Models
# ============================================================================

class AnimationObject(BaseModel):
    """
    Represents a single visual object in an animation scene.
    
    Supported types:
    - Shapes: circle, square, rectangle, triangle, polygon
    - Math: text, math_formula, equation
    - Graphics: graph, axis, vector, arrow, line
    - Data viz: bar, scatter, plot
    
    Example:
        {
            "id": "obj_sine_graph",
            "type": "graph",
            "params": {
                "function": "sin",
                "x_range": [-3.14, 3.14],
                "color": "BLUE",
                "label": "y = sin(x)"
            }
        }
    """
    id: str = Field(
        ...,
        description="Unique identifier for this object"
    )
    type: str = Field(
        ...,
        description="Type of animation object (circle, text, graph, etc.)"
    )
    params: dict = Field(
        default_factory=dict,
        description="Object-specific parameters (position, size, color, etc.)"
    )


class AnimationAction(BaseModel):
    """
    Represents a single animation action applied to an object.
    
    Supported action types:
    - Appearance: create, fade_in, fade_out, write
    - Transform: move_to, rotate, scale, morph
    - Emphasis: highlight, indicate, flash
    - Path: trace_path, animate_along_curve
    
    Example:
        {
            "id": "act_001",
            "target_object_id": "obj_sine_graph",
            "action_type": "create",
            "params": {"run_time": 2},
            "start_time": 0.0,
            "end_time": 2.0
        }
    """
    id: str = Field(
        ...,
        description="Unique identifier for this action"
    )
    target_object_id: str = Field(
        ...,
        description="ID of the object this action affects"
    )
    action_type: str = Field(
        ...,
        description="Type of animation action (create, move_to, rotate, etc.)"
    )
    params: dict = Field(
        default_factory=dict,
        description="Action-specific parameters (destination, angle, duration, etc.)"
    )
    start_time: float = Field(
        ...,
        ge=0,
        description="When this action begins (seconds from scene start)"
    )
    end_time: float = Field(
        ...,
        ge=0,
        description="When this action completes (seconds from scene start)"
    )
    
    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Ensure end_time is after start_time."""
        if 'start_time' in info.data and v <= info.data['start_time']:
            raise ValueError('end_time must be greater than start_time')
        return v


class SceneInstruction(BaseModel):
    """
    Represents a complete scene with objects and their animations.
    
    A scene is a logical segment of the video focusing on one concept.
    
    Example:
        {
            "scene_id": "scene_001",
            "title": "Sine Wave Introduction",
            "description": "Show a sine wave and label its key features",
            "objects": [...],
            "actions": [...],
            "start_time": 0.0,
            "end_time": 10.0
        }
    """
    scene_id: str = Field(
        ...,
        description="Unique identifier for this scene"
    )
    title: str = Field(
        ...,
        description="Human-readable title for the scene"
    )
    description: str = Field(
        default="",
        description="Detailed description of what happens in this scene"
    )
    objects: list[AnimationObject] = Field(
        default_factory=list,
        description="All objects that appear in this scene"
    )
    actions: list[AnimationAction] = Field(
        default_factory=list,
        description="All animations that occur in this scene"
    )
    start_time: float = Field(
        ...,
        ge=0,
        description="When this scene begins (seconds from video start)"
    )
    end_time: float = Field(
        ...,
        ge=0,
        description="When this scene ends (seconds from video start)"
    )
    
    @field_validator('end_time')
    @classmethod
    def validate_end_time(cls, v, info):
        """Ensure end_time is after start_time."""
        if 'start_time' in info.data and v <= info.data['start_time']:
            raise ValueError('end_time must be greater than start_time')
        return v


class AnimationPlan(BaseModel):
    """
    Complete animation plan containing all scenes and timing.
    
    This is the structured representation generated from natural language
    that will be rendered into a video.
    
    Example:
        {
            "plan_id": "plan_abc123",
            "description": "Educational video about sine waves",
            "total_duration": 30.0,
            "scenes": [...]
        }
    """
    plan_id: str = Field(
        ...,
        description="Unique identifier for this animation plan"
    )
    description: str = Field(
        ...,
        description="Original description or summary of the plan"
    )
    total_duration: float = Field(
        ...,
        ge=0,
        description="Total duration of all scenes combined (seconds)"
    )
    scenes: list[SceneInstruction] = Field(
        default_factory=list,
        description="Ordered list of scenes that make up the animation"
    )


# ============================================================================
# Job Management Models
# ============================================================================

class VideoJob(BaseModel):
    """
    Represents a video generation job and its current state.
    
    Status transitions:
    PENDING → PROCESSING → COMPLETED (success)
                         → FAILED (error)
    
    Example:
        {
            "job_id": "job_xyz789",
            "status": "PROCESSING",
            "progress": 0.45,
            "message": "Rendering scene 2 of 4",
            "animation_plan": {...},
            "output_video_path": null,
            "error_details": null
        }
    """
    job_id: str = Field(
        ...,
        description="Unique identifier for this job"
    )
    status: Literal["PENDING", "PROCESSING", "COMPLETED", "FAILED"] = Field(
        default="PENDING",
        description="Current status of the job"
    )
    progress: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Progress from 0.0 to 1.0"
    )
    message: str | None = Field(
        default=None,
        description="Human-readable status message"
    )
    description: str | None = Field(
        default=None,
        description="Original video description from request"
    )
    duration_seconds: int | None = Field(
        default=None,
        description="Requested video duration"
    )
    difficulty: str | None = Field(
        default=None,
        description="Difficulty level (basic/intermediate/advanced)"
    )
    language: str | None = Field(
        default=None,
        description="Language code"
    )
    topic: str | None = Field(
        default=None,
        description="Video topic/subject"
    )
    animation_plan: AnimationPlan | None = Field(
        default=None,
        description="Generated animation plan (available after parsing)"
    )
    output_video_path: str | None = Field(
        default=None,
        description="Path to the rendered video file (available when completed)"
    )
    output_url: str | None = Field(
        default=None,
        description="URL to access the generated video"
    )
    error_details: str | None = Field(
        default=None,
        description="Error message and stack trace if status is FAILED"
    )
    created_at: datetime | None = Field(
        default=None,
        description="Timestamp when job was created"
    )
    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when job was last updated"
    )


class VideoJobResponse(BaseModel):
    """
    Response model for job status queries.
    
    This is what the API returns to clients checking job progress.
    
    Example:
        {
            "job_id": "job_xyz789",
            "status": "COMPLETED",
            "progress": 1.0,
            "message": "Video generation completed successfully",
            "output_url": "/output/videos/job_xyz789.mp4",
            "animation_plan": {...}
        }
    """
    job_id: str = Field(
        ...,
        description="Unique identifier for this job"
    )
    status: str = Field(
        ...,
        description="Current status (PENDING, PROCESSING, COMPLETED, FAILED)"
    )
    progress: float = Field(
        ...,
        description="Progress from 0.0 to 1.0"
    )
    message: str | None = Field(
        default=None,
        description="Human-readable status message"
    )
    output_url: str | None = Field(
        default=None,
        description="URL or path to the generated video (when completed)"
    )
    animation_plan: AnimationPlan | None = Field(
        default=None,
        description="Generated animation plan (optional, for debugging)"
    )
    error_details: str | None = Field(
        default=None,
        description="Error information if status is FAILED"
    )

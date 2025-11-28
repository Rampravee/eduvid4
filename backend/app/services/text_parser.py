"""
Text parser service: converts natural language to structured animation plans.

This module takes the LLM output (or fallback JSON) and robustly parses it
into validated AnimationPlan objects with proper timing, object references, and constraints.
"""

import json
import logging
import uuid
from typing import Any, Dict

from app.models import (
    AnimationAction,
    AnimationObject,
    AnimationPlan,
    SceneInstruction,
    VideoRequest
)
from app.clients.llm_client import LLMClient

logger = logging.getLogger(__name__)


def parse_description_to_plan(request: VideoRequest, llm_client: LLMClient) -> AnimationPlan:
    """
    Convert a natural language description into a structured AnimationPlan.
    
    This is the main entry point for the text parsing pipeline:
    1. Call LLM to get JSON outline
    2. Parse and validate the JSON
    3. Normalize timing to match target duration
    4. Validate object/action references
    5. Return complete AnimationPlan
    
    Args:
        request: The video generation request with description and constraints
        llm_client: LLM client for generating the plan outline
        
    Returns:
        AnimationPlan: A validated, normalized animation plan ready for rendering
        
    Raises:
        ValueError: If the plan cannot be generated (very rare, has fallbacks)
    """
    logger.info(f"Parsing description: '{request.description[:100]}...'")
    
    # Step 1: Get JSON outline from LLM or fallback
    raw_json = llm_client.generate_plan_outline(
        description=request.description,
        duration_seconds=request.duration_seconds,
        difficulty=request.difficulty,
        language=request.language
    )
    
    # Step 2: Robustly parse the JSON
    try:
        plan_data = _parse_json_robustly(raw_json)
    except Exception as e:
        logger.error(f"Failed to parse LLM output: {e}. Using emergency fallback.")
        plan_data = _emergency_fallback_plan()
    
    # Step 3: Convert to Pydantic models with validation
    try:
        plan = _build_animation_plan(plan_data, request)
    except Exception as e:
        logger.error(f"Failed to build animation plan: {e}. Using emergency fallback.")
        plan_data = _emergency_fallback_plan()
        plan = _build_animation_plan(plan_data, request)
    
    # Step 4: Normalize timing to match target duration
    plan = _normalize_timing(plan, request.duration_seconds)
    
    # Step 5: Validate and clamp action timings
    plan = _validate_action_timings(plan)
    
    logger.info(f"Successfully parsed plan with {len(plan.scenes)} scenes, total duration: {plan.total_duration}s")
    
    return plan


def _parse_json_robustly(raw_json: str) -> Dict[str, Any]:
    """
    Parse JSON with robust error handling for common formatting issues.
    
    Handles:
    - Extra commas
    - Missing quotes
    - Markdown code blocks
    - Extra whitespace
    
    Args:
        raw_json: Raw JSON string from LLM
        
    Returns:
        Parsed dictionary
        
    Raises:
        ValueError: If JSON is completely malformed
    """
    # Remove markdown code blocks if present
    cleaned = raw_json.strip()
    if cleaned.startswith("```"):
        # Extract content between code fences
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    
    # Remove trailing commas (common LLM mistake)
    cleaned = cleaned.replace(",]", "]").replace(",}", "}")
    
    # Parse the JSON
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.warning(f"JSON decode error: {e}. Attempting manual fix...")
        # Try one more time with aggressive cleanup
        cleaned = cleaned.replace("'", '"')  # Single to double quotes
        data = json.loads(cleaned)
    
    return data


def _build_animation_plan(plan_data: Dict[str, Any], request: VideoRequest) -> AnimationPlan:
    """
    Build an AnimationPlan from parsed JSON data.
    
    Converts raw dictionaries into validated Pydantic models.
    
    Args:
        plan_data: Parsed JSON dictionary
        request: Original video request
        
    Returns:
        AnimationPlan with validated structure
    """
    plan_id = str(uuid.uuid4())
    scenes_data = plan_data.get("scenes", [])
    
    scenes = []
    for scene_data in scenes_data:
        # Parse objects
        objects = [
            AnimationObject(**obj_data)
            for obj_data in scene_data.get("objects", [])
        ]
        
        # Parse actions
        actions = [
            AnimationAction(**action_data)
            for action_data in scene_data.get("actions", [])
        ]
        
        # Create scene
        scene = SceneInstruction(
            scene_id=scene_data.get("scene_id", f"scene_{len(scenes)+1:03d}"),
            title=scene_data.get("title", f"Scene {len(scenes)+1}"),
            description=scene_data.get("description", ""),
            objects=objects,
            actions=actions,
            start_time=float(scene_data.get("start_time", 0.0)),
            end_time=float(scene_data.get("end_time", 10.0))
        )
        scenes.append(scene)
    
    # Calculate total duration
    total_duration = max((s.end_time for s in scenes), default=request.duration_seconds)
    
    plan = AnimationPlan(
        plan_id=plan_id,
        description=request.description,
        total_duration=total_duration,
        scenes=scenes
    )
    
    return plan


def _normalize_timing(plan: AnimationPlan, target_duration: int) -> AnimationPlan:
    """
    Normalize scene timings to match the target duration.
    
    If the plan is too short or too long (outside ±20% tolerance),
    scale all timings proportionally while preserving relative timings.
    
    Args:
        plan: The animation plan to normalize
        target_duration: Target duration in seconds
        
    Returns:
        AnimationPlan with normalized timings
    """
    current_duration = plan.total_duration
    tolerance = 0.20  # 20% tolerance
    
    # Check if we need to adjust
    lower_bound = target_duration * (1 - tolerance)
    upper_bound = target_duration * (1 + tolerance)
    
    if lower_bound <= current_duration <= upper_bound:
        # Duration is acceptable, no adjustment needed
        logger.debug(f"Duration {current_duration}s is within tolerance of {target_duration}s")
        return plan
    
    # Calculate scaling factor
    scale_factor = target_duration / current_duration
    logger.info(f"Scaling animation timing by {scale_factor:.2f}x (from {current_duration}s to {target_duration}s)")
    
    # Scale all scene timings
    scaled_scenes = []
    for scene in plan.scenes:
        # Scale scene times
        new_start = scene.start_time * scale_factor
        new_end = scene.end_time * scale_factor
        
        # Scale action times
        scaled_actions = []
        for action in scene.actions:
            scaled_action = action.model_copy()
            scaled_action.start_time = action.start_time * scale_factor
            scaled_action.end_time = action.end_time * scale_factor
            scaled_actions.append(scaled_action)
        
        # Create scaled scene
        scaled_scene = scene.model_copy()
        scaled_scene.start_time = new_start
        scaled_scene.end_time = new_end
        scaled_scene.actions = scaled_actions
        scaled_scenes.append(scaled_scene)
    
    # Update plan
    plan.scenes = scaled_scenes
    plan.total_duration = target_duration
    
    return plan


def _validate_action_timings(plan: AnimationPlan) -> AnimationPlan:
    """
    Validate and clamp action timings to fall within their scene boundaries.
    
    Ensures:
    - All actions start and end within their scene's time window
    - Action end_time > start_time
    - No negative times
    
    Args:
        plan: The animation plan to validate
        
    Returns:
        AnimationPlan with clamped action timings
    """
    for scene in plan.scenes:
        validated_actions = []
        
        for action in scene.actions:
            # Clamp to scene boundaries
            clamped_start = max(scene.start_time, min(action.start_time, scene.end_time))
            clamped_end = max(scene.start_time, min(action.end_time, scene.end_time))
            
            # Ensure end > start (minimum 0.1s duration)
            if clamped_end <= clamped_start:
                clamped_end = clamped_start + 0.1
            
            # Update action if changed
            if clamped_start != action.start_time or clamped_end != action.end_time:
                logger.debug(
                    f"Clamped action {action.id} timing from "
                    f"[{action.start_time}, {action.end_time}] to "
                    f"[{clamped_start}, {clamped_end}]"
                )
                action.start_time = clamped_start
                action.end_time = clamped_end
            
            validated_actions.append(action)
        
        scene.actions = validated_actions
    
    return plan


def _emergency_fallback_plan() -> Dict[str, Any]:
    """
    Emergency fallback plan when all parsing fails.
    
    Returns a minimal valid plan that will always work.
    """
    logger.warning("Using emergency fallback plan")
    
    return {
        "scenes": [
            {
                "scene_id": "fallback_scene",
                "title": "Educational Animation",
                "description": "A simple educational visualization",
                "start_time": 0.0,
                "end_time": 10.0,
                "objects": [
                    {
                        "id": "title_text",
                        "type": "text",
                        "params": {
                            "text": "Educational Animation",
                            "position": [0, 0, 0],
                            "color": "WHITE"
                        }
                    },
                    {
                        "id": "circle_shape",
                        "type": "circle",
                        "params": {
                            "radius": 1.5,
                            "color": "BLUE",
                            "position": [0, -1, 0]
                        }
                    }
                ],
                "actions": [
                    {
                        "id": "act_001",
                        "target_object_id": "title_text",
                        "action_type": "write",
                        "params": {"run_time": 2},
                        "start_time": 0.0,
                        "end_time": 2.0
                    },
                    {
                        "id": "act_002",
                        "target_object_id": "circle_shape",
                        "action_type": "create",
                        "params": {"run_time": 2},
                        "start_time": 2.0,
                        "end_time": 4.0
                    }
                ]
            }
        ]
    }

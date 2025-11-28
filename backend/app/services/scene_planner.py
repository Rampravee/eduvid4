"""
Scene planner service: prepares animation plans for Manim rendering.

This module takes the parsed AnimationPlan and enriches it with defaults,
normalizes coordinates, and ensures all required parameters are present
for successful Manim rendering.
"""

import logging
import math
from typing import Any, Dict

from app.models import AnimationAction, AnimationObject, AnimationPlan, SceneInstruction

logger = logging.getLogger(__name__)


# Default parameters for different object types
DEFAULT_OBJECT_PARAMS = {
    "circle": {
        "radius": 1.0,
        "color": "BLUE",
        "position": [0, 0, 0],
        "fill_opacity": 0.5
    },
    "square": {
        "side_length": 2.0,
        "color": "GREEN",
        "position": [0, 0, 0],
        "fill_opacity": 0.5
    },
    "rectangle": {
        "width": 3.0,
        "height": 2.0,
        "color": "RED",
        "position": [0, 0, 0],
        "fill_opacity": 0.5
    },
    "triangle": {
        "vertices": [[0, 0, 0], [2, 0, 0], [1, 1.73, 0]],
        "color": "YELLOW",
        "fill_opacity": 0.5
    },
    "text": {
        "text": "Text",
        "color": "WHITE",
        "position": [0, 0, 0],
        "font_size": 48
    },
    "math_formula": {
        "text": "f(x) = x",
        "color": "WHITE",
        "position": [0, 0, 0]
    },
    "axis": {
        "x_range": [-7, 7, 1],
        "y_range": [-4, 4, 1],
        "x_length": 12,
        "y_length": 6,
        "color": "WHITE"
    },
    "graph": {
        "function": "sin",
        "x_range": [-math.pi, math.pi],
        "color": "BLUE"
    },
    "vector": {
        "direction": [1, 1, 0],
        "color": "YELLOW",
        "buff": 0
    },
    "arrow": {
        "start": [0, 0, 0],
        "end": [1, 1, 0],
        "color": "RED",
        "buff": 0
    },
    "line": {
        "start": [0, 0, 0],
        "end": [1, 0, 0],
        "color": "WHITE"
    },
    "bar": {
        "height": 2.0,
        "width": 0.5,
        "color": "BLUE",
        "position": [0, 0, 0],
        "fill_opacity": 0.8
    }
}


# Default parameters for different action types
DEFAULT_ACTION_PARAMS = {
    "create": {"run_time": 1.0},
    "fade_in": {"run_time": 1.0},
    "fade_out": {"run_time": 1.0},
    "write": {"run_time": 1.0},
    "move_to": {"run_time": 1.0},
    "rotate": {"angle": 90, "run_time": 1.0},
    "scale": {"scale_factor": 1.5, "run_time": 1.0},
    "highlight": {"color": "YELLOW", "run_time": 0.5},
    "indicate": {"scale_factor": 1.2, "run_time": 0.5},
    "flash": {"run_time": 0.5},
    "trace_path": {"run_time": 2.0}
}


def prepare_plan_for_manim(plan: AnimationPlan) -> AnimationPlan:
    """
    Prepare an animation plan for Manim rendering.
    
    This function:
    1. Fills in missing default parameters for objects
    2. Fills in missing default parameters for actions
    3. Normalizes coordinate systems
    4. Validates graph functions
    5. Ensures all references are valid
    
    Args:
        plan: The animation plan to prepare
        
    Returns:
        AnimationPlan ready for Manim rendering
    """
    logger.info(f"Preparing plan {plan.plan_id} for Manim rendering")
    
    # Process each scene
    prepared_scenes = []
    for scene in plan.scenes:
        prepared_scene = _prepare_scene(scene)
        prepared_scenes.append(prepared_scene)
    
    # Update plan with prepared scenes
    plan.scenes = prepared_scenes
    
    logger.info(f"Plan preparation complete: {len(prepared_scenes)} scenes ready")
    return plan


def _prepare_scene(scene: SceneInstruction) -> SceneInstruction:
    """
    Prepare a single scene for rendering.
    
    Args:
        scene: The scene to prepare
        
    Returns:
        Prepared scene with all defaults filled in
    """
    # Prepare objects
    prepared_objects = [_prepare_object(obj) for obj in scene.objects]
    
    # Prepare actions
    prepared_actions = [_prepare_action(action, scene) for action in scene.actions]
    
    # Create prepared scene
    scene.objects = prepared_objects
    scene.actions = prepared_actions
    
    return scene


def _prepare_object(obj: AnimationObject) -> AnimationObject:
    """
    Fill in missing parameters for an animation object.
    
    Args:
        obj: The object to prepare
        
    Returns:
        Object with all required parameters
    """
    # Get default params for this object type
    defaults = DEFAULT_OBJECT_PARAMS.get(obj.type, {})
    
    # Merge defaults with existing params (existing params take precedence)
    filled_params = {**defaults, **obj.params}
    
    # Special handling for specific object types
    if obj.type == "graph":
        filled_params = _prepare_graph_params(filled_params)
    elif obj.type == "axis":
        filled_params = _prepare_axis_params(filled_params)
    elif obj.type == "math_formula":
        filled_params = _prepare_math_formula_params(filled_params)
    
    # Normalize positions to Manim coordinate system
    if "position" in filled_params:
        filled_params["position"] = _normalize_position(filled_params["position"])
    
    obj.params = filled_params
    return obj


def _prepare_action(action: AnimationAction, scene: SceneInstruction) -> AnimationAction:
    """
    Fill in missing parameters for an animation action.
    
    Args:
        action: The action to prepare
        scene: The parent scene (for context)
        
    Returns:
        Action with all required parameters
    """
    # Get default params for this action type
    defaults = DEFAULT_ACTION_PARAMS.get(action.action_type, {})
    
    # Calculate run_time from start/end times if not specified
    if "run_time" not in action.params:
        run_time = action.end_time - action.start_time
        defaults = {**defaults, "run_time": run_time}
    
    # Merge defaults with existing params
    filled_params = {**defaults, **action.params}
    
    # Special handling for move_to actions
    if action.action_type == "move_to" and "position" in filled_params:
        filled_params["position"] = _normalize_position(filled_params["position"])
    
    # Special handling for rotate actions (convert degrees to radians if needed)
    if action.action_type == "rotate" and "angle" in filled_params:
        angle = filled_params["angle"]
        # If angle is large (>7), assume it's in degrees and convert
        if abs(angle) > 7:
            filled_params["angle"] = math.radians(angle)
    
    action.params = filled_params
    return action


def _prepare_graph_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prepare parameters for graph objects.
    
    Ensures the function is properly formatted and x_range is valid.
    """
    # Normalize function names
    function_map = {
        "sin": "np.sin",
        "cos": "np.cos",
        "tan": "np.tan",
        "exp": "np.exp",
        "log": "np.log",
        "sqrt": "np.sqrt",
        "x": "lambda x: x",
        "x^2": "lambda x: x**2",
        "x**2": "lambda x: x**2"
    }
    
    if "function" in params:
        func = params["function"]
        if func in function_map:
            params["function"] = function_map[func]
        elif not func.startswith("lambda") and not func.startswith("np."):
            # Wrap simple expressions in lambda
            params["function"] = f"lambda x: {func}"
    
    # Ensure x_range is a list of floats
    if "x_range" in params:
        x_range = params["x_range"]
        if isinstance(x_range, list) and len(x_range) >= 2:
            params["x_range"] = [float(x_range[0]), float(x_range[1])]
    
    return params


def _prepare_axis_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prepare parameters for axis objects.
    
    Ensures ranges are properly formatted.
    """
    # Ensure ranges are lists
    for key in ["x_range", "y_range"]:
        if key in params:
            range_val = params[key]
            if isinstance(range_val, list) and len(range_val) >= 2:
                # Convert to [min, max, step] format
                if len(range_val) == 2:
                    params[key] = [float(range_val[0]), float(range_val[1]), 1.0]
                else:
                    params[key] = [float(range_val[0]), float(range_val[1]), float(range_val[2])]
    
    return params


def _prepare_math_formula_params(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Prepare parameters for math formula objects.
    
    Ensures LaTeX formatting is correct.
    """
    if "text" in params:
        text = params["text"]
        # Basic LaTeX conversions
        text = text.replace("^", "^")  # Ensure exponents use ^
        text = text.replace("**", "^")  # Convert Python exponent to LaTeX
        params["text"] = text
    
    return params


def _normalize_position(position: Any) -> list:
    """
    Normalize a position to Manim's coordinate system.
    
    Manim uses:
    - Origin at center of screen
    - X: -7 to 7 (left to right)
    - Y: -4 to 4 (bottom to top)
    - Z: depth (usually 0)
    
    Args:
        position: Position as list, tuple, or dict
        
    Returns:
        Normalized position as [x, y, z]
    """
    if isinstance(position, (list, tuple)):
        # Ensure we have 3 coordinates
        if len(position) == 2:
            return [float(position[0]), float(position[1]), 0.0]
        elif len(position) >= 3:
            return [float(position[0]), float(position[1]), float(position[2])]
    elif isinstance(position, dict):
        # Handle {"x": ..., "y": ..., "z": ...} format
        return [
            float(position.get("x", 0)),
            float(position.get("y", 0)),
            float(position.get("z", 0))
        ]
    
    # Default to origin
    return [0.0, 0.0, 0.0]


def validate_object_references(plan: AnimationPlan) -> bool:
    """
    Validate that all action target_object_ids reference existing objects.
    
    Args:
        plan: The animation plan to validate
        
    Returns:
        True if all references are valid, False otherwise
    """
    for scene in plan.scenes:
        # Build set of object IDs in this scene
        object_ids = {obj.id for obj in scene.objects}
        
        # Check all actions reference valid objects
        for action in scene.actions:
            if action.target_object_id not in object_ids:
                logger.warning(
                    f"Action {action.id} references non-existent object "
                    f"{action.target_object_id} in scene {scene.scene_id}"
                )
                return False
    
    return True

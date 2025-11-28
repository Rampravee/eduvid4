"""
Manim renderer: converts animation plans into rendered video files.

This module generates Python code that uses the Manim library to create
animations, then executes the code to produce the final video output.
"""

import logging
import subprocess
import tempfile
from pathlib import Path
from textwrap import dedent
from typing import Dict, List

from app.config import Settings
from app.models import AnimationAction, AnimationObject, AnimationPlan, SceneInstruction

logger = logging.getLogger(__name__)


def render_animation_plan(plan: AnimationPlan, output_path: str, settings: Settings) -> str:
    """
    Render an animation plan to a video file using Manim.
    
    This is the main entry point for video rendering:
    1. Generate a Python file with Manim Scene class
    2. Execute the file using Manim CLI or programmatically
    3. Move the output to the desired location
    4. Return the path to the rendered video
    
    Args:
        plan: The animation plan to render
        output_path: Where to save the final video (e.g., /output/videos/job_123.mp4)
        settings: Application settings
        
    Returns:
        Path to the rendered video file
        
    Raises:
        RuntimeError: If rendering fails
    """
    logger.info(f"Starting Manim render for plan {plan.plan_id}")
    
    # Step 1: Generate the Manim scene Python code
    scene_code = _generate_manim_scene(plan, settings)
    
    # Step 2: Write code to temporary file
    tmp_dir = settings.get_tmp_dir()
    scene_file = tmp_dir / f"scene_{plan.plan_id}.py"
    
    logger.debug(f"Writing Manim scene to {scene_file}")
    with open(scene_file, "w", encoding="utf-8") as f:
        f.write(scene_code)
    
    # Step 3: Execute Manim to render the video
    rendered_path = _execute_manim_render(scene_file, output_path, settings)
    
    logger.info(f"Successfully rendered video to {rendered_path}")
    return rendered_path


def _generate_manim_scene(plan: AnimationPlan, settings: Settings) -> str:
    """
    Generate complete Python code for a Manim scene.
    
    Args:
        plan: The animation plan
        settings: Application settings
        
    Returns:
        Complete Python code as a string
    """
    # Build imports
    imports = _generate_imports()
    
    # Build the scene class with all scenes
    scene_class = _generate_scene_class(plan)
    
    # Combine everything
    code = f"{imports}\n\n{scene_class}\n"
    
    return code


def _generate_imports() -> str:
    """Generate import statements for Manim."""
    return dedent("""
        from manim import *
        import numpy as np
    """).strip()


def _sanitize_comment(text: str) -> str:
    """
    Sanitize text for use in Python comments.
    Removes/replaces special unicode characters that might cause syntax errors.
    Also handles multi-line text by converting to single line.
    """
    # Replace common special characters
    replacements = {
        '²': '^2',
        '³': '^3',
        '°': ' degrees',
        '×': '*',
        '÷': '/',
        '≠': '!=',
        '≤': '<=',
        '≥': '>=',
        '→': '->',
        '←': '<-',
        '↔': '<->',
        '√': 'sqrt',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    # Remove any remaining non-ASCII characters
    text = text.encode('ascii', errors='ignore').decode('ascii')
    
    # Convert multi-line to single line
    text = ' '.join(text.split())
    
    return text


def _generate_scene_class(plan: AnimationPlan) -> str:
    """
    Generate the main Scene class that contains all animations.
    
    Args:
        plan: The animation plan
        
    Returns:
        Python code for the Scene class
    """
    # Start class definition
    clean_description = _sanitize_comment(plan.description)
    code_lines = [
        "class GeneratedScene(Scene):",
        "    def construct(self):",
        "        # Auto-generated educational animation",
        f"        # Description: {clean_description}",
        ""
    ]
    
    # Process each scene
    for scene in plan.scenes:
        clean_title = _sanitize_comment(scene.title)
        clean_scene_desc = _sanitize_comment(scene.description)
        code_lines.append(f"        # Scene: {clean_title}")
        code_lines.append(f"        # {clean_scene_desc}")
        code_lines.append("")
        
        # Create all objects in this scene
        object_vars = _generate_object_creations(scene)
        code_lines.extend(object_vars)
        code_lines.append("")
        
        # Execute all actions in this scene
        action_code = _generate_action_animations(scene)
        code_lines.extend(action_code)
        code_lines.append("")
        
        # Add wait between scenes if not the last scene
        code_lines.append("        self.wait(0.5)")
        code_lines.append("")
    
    return "\n".join(code_lines)


def _generate_object_creations(scene: SceneInstruction) -> List[str]:
    """
    Generate code to create all objects in a scene.
    
    Args:
        scene: The scene instruction
        
    Returns:
        List of code lines
    """
    lines = []
    
    for obj in scene.objects:
        var_name = _sanitize_var_name(obj.id)
        creation_code = _create_object_code(obj, var_name)
        lines.append(f"        {creation_code}")
    
    return lines


def _create_object_code(obj: AnimationObject, var_name: str) -> str:
    """
    Generate code to create a single Manim object.
    
    Args:
        obj: The animation object
        var_name: Variable name to use
        
    Returns:
        Single line of Python code
    """
    obj_type = obj.type
    params = obj.params
    
    # Map object types to Manim classes
    if obj_type == "circle":
        radius = params.get("radius", 1.0)
        color = params.get("color", "BLUE")
        return f"{var_name} = Circle(radius={radius}, color={color})"
    
    elif obj_type == "square":
        side = params.get("side_length", 2.0)
        color = params.get("color", "GREEN")
        return f"{var_name} = Square(side_length={side}, color={color})"
    
    elif obj_type == "rectangle":
        width = params.get("width", 3.0)
        height = params.get("height", 2.0)
        color = params.get("color", "RED")
        return f"{var_name} = Rectangle(width={width}, height={height}, color={color})"
    
    elif obj_type == "triangle":
        vertices = params.get("vertices", [[0, 0, 0], [2, 0, 0], [1, 1.73, 0]])
        color = params.get("color", "YELLOW")
        return f"{var_name} = Polygon(*{vertices}, color={color})"
    
    elif obj_type == "text":
        text = params.get("text", "Text").replace('"', '\\"')
        color = params.get("color", "WHITE")
        font_size = params.get("font_size", 48)
        return f'{var_name} = Text("{text}", color={color}, font_size={font_size})'
    
    elif obj_type == "math_formula":
        # Use MathTex for proper LaTeX formula rendering
        text = params.get("text", "f(x) = x")
        color = params.get("color", "WHITE")
        font_size = params.get("font_size", 36)
        # Escape backslashes for Python string, but MathTex needs raw LaTeX
        # Scale the formula if font_size is specified
        scale_factor = font_size / 48  # Base size is 48
        return f'{var_name} = MathTex(r"{text}", color={color}).scale({scale_factor})'
    
    elif obj_type == "axis":
        x_range = params.get("x_range", [-7, 7, 1])
        y_range = params.get("y_range", [-4, 4, 1])
        x_length = params.get("x_length", 12)
        y_length = params.get("y_length", 6)
        return f"{var_name} = Axes(x_range={x_range}, y_range={y_range}, x_length={x_length}, y_length={y_length})"
    
    elif obj_type == "graph":
        # Graph requires an axes object - create both axes and graph as a VGroup
        function = params.get("function", "np.sin")
        color = params.get("color", "BLUE")
        x_range = params.get("x_range", [-3.14, 3.14])
        y_range = params.get("y_range", [-2, 2])
        
        # Determine appropriate y_range based on function if not provided
        if "y_range" not in params:
            if function in ["np.sin", "np.cos"]:
                y_range = [-1.5, 1.5]
            elif function in ["np.tan"]:
                y_range = [-4, 4]
            else:
                y_range = [-2, 2]
        
        # Determine step sizes for tick marks
        x_step = (x_range[1] - x_range[0]) / 6  # Approximately 6 ticks
        y_step = (y_range[1] - y_range[0]) / 4  # Approximately 4 ticks
        
        # Create axes with labels and graph together
        axes_var = f"{var_name}_axes"
        graph_var = f"{var_name}_graph"
        labels_var = f"{var_name}_labels"
        code = f"{axes_var} = Axes(\n"
        code += f"            x_range=[{x_range[0]}, {x_range[1]}, {x_step:.2f}],\n"
        code += f"            y_range=[{y_range[0]}, {y_range[1]}, {y_step:.2f}],\n"
        code += f"            x_length=10,\n"
        code += f"            y_length=6,\n"
        code += f"            axis_config={{'include_tip': True, 'numbers_to_include': None, 'font_size': 24}},\n"
        code += f"            tips=True\n"
        code += f"        )\n"
        code += f"        {axes_var}.add_coordinates()\n"
        code += f"        {labels_var} = {axes_var}.get_axis_labels(x_label='x', y_label='y')\n"
        code += f"        {graph_var} = {axes_var}.plot({function}, color={color})\n"
        code += f"        {var_name} = VGroup({axes_var}, {labels_var}, {graph_var})"
        return code
    
    elif obj_type == "vector":
        direction = params.get("direction", [1, 1, 0])
        color = params.get("color", "YELLOW")
        return f"{var_name} = Vector({direction}, color={color})"
    
    elif obj_type == "arrow":
        start = params.get("start", [0, 0, 0])
        end = params.get("end", [1, 1, 0])
        color = params.get("color", "RED")
        return f"{var_name} = Arrow(start={start}, end={end}, color={color})"
    
    elif obj_type == "line":
        start = params.get("start", [0, 0, 0])
        end = params.get("end", [1, 0, 0])
        color = params.get("color", "WHITE")
        return f"{var_name} = Line(start={start}, end={end}, color={color})"
    
    elif obj_type == "bar":
        height = params.get("height", 2.0)
        width = params.get("width", 0.5)
        color = params.get("color", "BLUE")
        position = params.get("position", [0, 0, 0])
        return f"{var_name} = Rectangle(width={width}, height={height}, color={color}).move_to({position})"
    
    else:
        # Default to a simple circle
        logger.warning(f"Unknown object type: {obj_type}, using Circle as fallback")
        return f"{var_name} = Circle()"


def _generate_action_animations(scene: SceneInstruction) -> List[str]:
    """
    Generate code to execute all actions in a scene.
    
    Args:
        scene: The scene instruction
        
    Returns:
        List of code lines
    """
    lines = []
    
    # Sort actions by start time
    sorted_actions = sorted(scene.actions, key=lambda a: a.start_time)
    
    for action in sorted_actions:
        action_code = _create_action_code(action, scene)
        if action_code:
            lines.append(f"        {action_code}")
    
    return lines


def _create_action_code(action: AnimationAction, scene: SceneInstruction) -> str:
    """
    Generate code for a single animation action.
    
    Args:
        action: The animation action
        scene: Parent scene (for object lookup)
        
    Returns:
        Single line of Python code
    """
    var_name = _sanitize_var_name(action.target_object_id)
    action_type = action.action_type
    params = action.params
    run_time = params.get("run_time", 1.0)
    
    # Map action types to Manim animations
    if action_type == "create":
        return f"self.play(Create({var_name}), run_time={run_time})"
    
    elif action_type == "fade_in":
        return f"self.play(FadeIn({var_name}), run_time={run_time})"
    
    elif action_type == "fade_out":
        return f"self.play(FadeOut({var_name}), run_time={run_time})"
    
    elif action_type == "write":
        return f"self.play(Write({var_name}), run_time={run_time})"
    
    elif action_type == "move_to":
        position = params.get("position", [0, 0, 0])
        return f"self.play({var_name}.animate.move_to({position}), run_time={run_time})"
    
    elif action_type == "rotate":
        angle = params.get("angle", 1.57)  # 90 degrees in radians
        return f"self.play(Rotate({var_name}, angle={angle}), run_time={run_time})"
    
    elif action_type == "scale":
        scale_factor = params.get("scale_factor", 1.5)
        return f"self.play({var_name}.animate.scale({scale_factor}), run_time={run_time})"
    
    elif action_type == "highlight":
        color = params.get("color", "YELLOW")
        return f"self.play({var_name}.animate.set_color({color}), run_time={run_time})"
    
    elif action_type == "indicate":
        return f"self.play(Indicate({var_name}), run_time={run_time})"
    
    elif action_type == "flash":
        return f"self.play(Flash({var_name}), run_time={run_time})"
    
    else:
        logger.warning(f"Unknown action type: {action_type}")
        return f"# Unknown action: {action_type}"


def _execute_manim_render(scene_file: Path, output_path: str, settings: Settings) -> str:
    """
    Execute Manim to render the scene file.
    
    Args:
        scene_file: Path to the Python file containing the scene
        output_path: Desired output path for the video
        settings: Application settings
        
    Returns:
        Path to the rendered video
        
    Raises:
        RuntimeError: If rendering fails
    """
    # Map quality settings to Manim CLI flags
    quality_flags = {
        "low_quality": "-ql",
        "medium_quality": "-qm",
        "high_quality": "-qh",
        "production_quality": "-qk"
    }
    
    quality_flag = quality_flags.get(settings.MANIM_QUALITY, "-qm")
    
    # Build the Manim command
    # -p: preview (we'll handle file moving ourselves)
    # --disable_caching: avoid cache issues
    # -o: output filename
    output_filename = Path(output_path).name
    
    cmd = [
        "manim",
        quality_flag,
        "--disable_caching",
        "-o", output_filename,
        str(scene_file),
        "GeneratedScene"
    ]
    
    logger.info(f"Executing Manim: {' '.join(cmd)}")
    
    try:
        # Run Manim
        result = subprocess.run(
            cmd,
            cwd=str(scene_file.parent),
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode != 0:
            logger.error(f"Manim stderr: {result.stderr}")
            raise RuntimeError(f"Manim rendering failed: {result.stderr}")
        
        logger.debug(f"Manim stdout: {result.stdout}")
        
        # Find the rendered video
        # Manim typically outputs to media/videos/<scene_file_name>/<quality>/
        media_dir = scene_file.parent / "media" / "videos" / scene_file.stem / settings.MANIM_QUALITY
        rendered_file = media_dir / output_filename
        
        if not rendered_file.exists():
            # Try alternate locations
            for quality in ["low_quality", "medium_quality", "high_quality", "480p15", "720p30", "1080p60"]:
                alt_path = scene_file.parent / "media" / "videos" / scene_file.stem / quality / output_filename
                if alt_path.exists():
                    rendered_file = alt_path
                    break
        
        if not rendered_file.exists():
            raise RuntimeError(f"Rendered video not found at expected location: {rendered_file}")
        
        # Move to final output location
        output_path_obj = Path(output_path)
        output_path_obj.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy the file
        import shutil
        shutil.copy2(rendered_file, output_path)
        
        logger.info(f"Moved rendered video from {rendered_file} to {output_path}")
        
        return output_path
        
    except subprocess.TimeoutExpired:
        raise RuntimeError("Manim rendering timed out after 5 minutes")
    except Exception as e:
        logger.error(f"Rendering error: {e}")
        raise RuntimeError(f"Failed to render animation: {e}")


def _sanitize_var_name(name: str) -> str:
    """
    Convert an object ID to a valid Python variable name.
    
    Args:
        name: The object ID
        
    Returns:
        Valid Python variable name
    """
    # Replace invalid characters with underscores
    sanitized = "".join(c if c.isalnum() or c == "_" else "_" for c in name)
    
    # Ensure it doesn't start with a number
    if sanitized and sanitized[0].isdigit():
        sanitized = "obj_" + sanitized
    
    return sanitized or "obj_default"

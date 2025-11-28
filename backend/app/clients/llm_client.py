"""
LLM client for generating animation plans from natural language descriptions.

This client can connect to external LLM APIs (like OpenAI, Anthropic, etc.)
or fall back to deterministic templates when API keys are not configured.
"""

import json
import logging
from typing import Optional

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Client for interacting with Language Model APIs to generate animation plans.
    
    If LLM_API_KEY and LLM_API_URL are not configured, uses intelligent fallback
    templates to generate reasonable animation plans for common educational topics.
    """
    
    def __init__(self, settings: Settings):
        """
        Initialize the LLM client.
        
        Args:
            settings: Application settings containing LLM configuration
        """
        self.settings = settings
        self.api_key = settings.LLM_API_KEY
        self.api_url = settings.LLM_API_URL
        self.has_llm_config = bool(self.api_key and self.api_url)
        
        if not self.has_llm_config:
            logger.warning(
                "LLM API not configured (missing LLM_API_KEY or LLM_API_URL). "
                "Using fallback animation plan generator."
            )
    
    def generate_plan_outline(
        self,
        description: str,
        duration_seconds: int,
        difficulty: str,
        language: str
    ) -> str:
        """
        Generate an animation plan outline as a JSON string.
        
        Args:
            description: Natural language description of the animation
            duration_seconds: Target duration in seconds
            difficulty: Difficulty level (basic, intermediate, advanced)
            language: Language code (e.g., "en")
            
        Returns:
            JSON string containing the animation plan structure
        """
        if self.has_llm_config:
            try:
                return self._call_llm_api(description, duration_seconds, difficulty, language)
            except Exception as e:
                logger.error(f"LLM API call failed: {e}. Falling back to template.")
                return self._generate_fallback_plan(description, duration_seconds, difficulty)
        else:
            return self._generate_fallback_plan(description, duration_seconds, difficulty)
    
    def _call_llm_api(
        self,
        description: str,
        duration_seconds: int,
        difficulty: str,
        language: str
    ) -> str:
        """
        Make an API call to the LLM service.
        
        Args:
            description: Natural language description
            duration_seconds: Target duration
            difficulty: Difficulty level
            language: Language code
            
        Returns:
            JSON string from LLM response
            
        Raises:
            Exception: If API call fails
        """
        prompt = self._build_llm_prompt(description, duration_seconds, difficulty, language)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # This is a generic format - adjust based on your LLM provider
        payload = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert educational content creator specializing in generating structured animation plans for Manim library."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        with httpx.Client(timeout=30.0) as client:
            response = client.post(self.api_url, json=payload, headers=headers)
            response.raise_for_status()
            
            # Extract the JSON from the response (adjust based on API format)
            result = response.json()
            return result.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    def _build_llm_prompt(
        self,
        description: str,
        duration_seconds: int,
        difficulty: str,
        language: str
    ) -> str:
        """Build the prompt for the LLM."""
        return f"""
Generate a detailed animation plan for an educational video using the Manim library.

USER REQUEST: {description}
DURATION: {duration_seconds} seconds
DIFFICULTY: {difficulty}
LANGUAGE: {language}

Generate a JSON plan with the following structure:
{{
    "scenes": [
        {{
            "scene_id": "scene_001",
            "title": "Scene Title",
            "description": "What happens in this scene",
            "start_time": 0.0,
            "end_time": 10.0,
            "objects": [
                {{
                    "id": "obj_001",
                    "type": "graph|circle|square|text|math_formula|vector|arrow|axis|bar",
                    "params": {{
                        "position": [x, y],
                        "color": "BLUE",
                        "size": 1.0,
                        "label": "Optional label",
                        "function": "sin" (for graphs),
                        "x_range": [-3.14, 3.14] (for graphs)
                    }}
                }}
            ],
            "actions": [
                {{
                    "id": "act_001",
                    "target_object_id": "obj_001",
                    "action_type": "create|fade_in|fade_out|move_to|rotate|scale|highlight",
                    "params": {{}},
                    "start_time": 0.0,
                    "end_time": 2.0
                }}
            ]
        }}
    ]
}}

Guidelines:
1. Create 2-4 scenes that build upon each other pedagogically
2. Use Manim-compatible object types: graph, circle, square, rectangle, triangle, text, math_formula, vector, arrow, axis, bar
3. Use Manim animation types: create, fade_in, fade_out, move_to, rotate, scale, highlight, write
4. Ensure timing is logical and fills the duration
5. Include educational value appropriate for {difficulty} level
6. For math topics: use graphs, axes, formulas (MathTex format)
7. For algorithms: use bars, squares, arrows to visualize steps
8. For geometry: use shapes, vectors, transformations

Return ONLY valid JSON, no markdown formatting or extra text.
"""
    
    def _generate_fallback_plan(
        self,
        description: str,
        duration_seconds: int,
        difficulty: str
    ) -> str:
        """
        Generate a dynamic plan based on description analysis.
        
        Analyzes the description to create appropriate animations without
        relying on external LLM API.
        """
        desc_lower = description.lower()
        
        # Parse description for visual elements and actions
        plan = self._analyze_and_generate_plan(description, duration_seconds, difficulty)
        return json.dumps(plan)
    
    def _analyze_and_generate_plan(
        self,
        description: str,
        duration: int,
        difficulty: str
    ) -> dict:
        """
        Dynamically analyze description and generate appropriate animation plan.
        
        This function intelligently parses the user's description to create
        contextually appropriate animations.
        """
        desc_lower = description.lower()
        words = desc_lower.split()
        
        # Extract visual elements from description
        shapes = []
        colors = []
        math_concepts = []
        actions = []
        
        # Detect shapes mentioned
        shape_keywords = {
            "circle": "circle",
            "square": "square", 
            "rectangle": "rectangle",
            "triangle": "triangle",
            "line": "line",
            "arrow": "arrow",
            "dot": "circle",
            "point": "circle"
        }
        
        for word, shape_type in shape_keywords.items():
            if word in desc_lower:
                shapes.append(shape_type)
        
        # Detect colors
        color_keywords = ["red", "blue", "green", "yellow", "purple", "orange", "white", "black"]
        for color in color_keywords:
            if color in desc_lower:
                colors.append(color.upper())
        
        if not colors:
            colors = ["BLUE", "RED", "GREEN"]  # Default colors
        
        # Detect animation types
        action_keywords = {
            "grow": "create",
            "expand": "scale",
            "shrink": "scale",
            "move": "move_to",
            "moving": "move_to",
            "moves": "move_to",
            "slide": "move_to",
            "travel": "move_to",
            "across": "move_to",
            "rotate": "rotate",
            "spin": "rotate",
            "rotating": "rotate",
            "fade": "fade_in",
            "appear": "fade_in",
            "disappear": "fade_out",
            "show": "create",
            "display": "create",
            "draw": "create",
            "write": "write",
            "bounce": "move_to",
            "animate": "create",
            "growing": "scale",
            "expanding": "scale"
        }
        
        for keyword, action_type in action_keywords.items():
            if keyword in desc_lower:
                if action_type not in actions:  # Avoid duplicates
                    actions.append(action_type)
        
        if not actions:
            actions = ["create", "fade_in"]  # Default actions
        
        # Detect mathematical elements
        if any(word in desc_lower for word in ["graph", "function", "plot", "curve", "sin", "cos", "tan", "equation"]):
            math_concepts.append("graph")
        
        if any(word in desc_lower for word in ["axis", "axes", "coordinate"]):
            math_concepts.append("axes")
        
        # Detect mathematical formulas to include
        formulas_to_add = []
        
        # Pythagorean theorem
        if any(word in desc_lower for word in ["pythagorean", "pythagoras", "right triangle"]):
            formulas_to_add.append(("a^2 + b^2 = c^2", "Pythagorean Theorem"))
        
        # Circle formulas
        if any(word in desc_lower for word in ["area", "circle"]) and "circle" in desc_lower:
            formulas_to_add.append(("A = \\pi r^2", "Area of Circle"))
        if any(word in desc_lower for word in ["perimeter", "circumference"]):
            formulas_to_add.append(("C = 2\\pi r", "Circumference"))
        
        # Square formulas
        if "square" in desc_lower and any(word in desc_lower for word in ["area", "formula"]):
            formulas_to_add.append(("A = a^2", "Area of Square"))
        if "square" in desc_lower and "perimeter" in desc_lower:
            formulas_to_add.append(("P = 4a", "Perimeter of Square"))
        
        # Rectangle formulas
        if "rectangle" in desc_lower and "area" in desc_lower:
            formulas_to_add.append(("A = l \\times w", "Area of Rectangle"))
        if "rectangle" in desc_lower and "perimeter" in desc_lower:
            formulas_to_add.append(("P = 2(l + w)", "Perimeter of Rectangle"))
        
        # Triangle formulas
        if "triangle" in desc_lower and "area" in desc_lower:
            formulas_to_add.append(("A = \\frac{1}{2}bh", "Area of Triangle"))
        
        # Other math formulas
        if any(word in desc_lower for word in ["quadratic", "parabola"]):
            formulas_to_add.append(("x = \\frac{-b \\pm \\sqrt{b^2-4ac}}{2a}", "Quadratic Formula"))
        if any(word in desc_lower for word in ["slope", "linear"]):
            formulas_to_add.append(("m = \\frac{y_2 - y_1}{x_2 - x_1}", "Slope"))
        if "distance" in desc_lower and "formula" in desc_lower:
            formulas_to_add.append(("d = \\sqrt{(x_2-x_1)^2 + (y_2-y_1)^2}", "Distance"))
        
        # Trigonometry (only if not graphing)
        if "sine" in desc_lower and "triangle" in desc_lower:
            formulas_to_add.append(("\\sin(\\theta) = \\frac{opposite}{hypotenuse}", "Sine"))
        if "cosine" in desc_lower and "triangle" in desc_lower:
            formulas_to_add.append(("\\cos(\\theta) = \\frac{adjacent}{hypotenuse}", "Cosine"))
        if "tangent" in desc_lower and "triangle" in desc_lower:
            formulas_to_add.append(("\\tan(\\theta) = \\frac{opposite}{adjacent}", "Tangent"))
        
        # Extract numbers for parameters
        import re
        numbers = re.findall(r'\d+', description)
        
        # Build dynamic scenes
        scenes = []
        num_scenes = max(1, min(3, duration // 10))  # 1-3 scenes based on duration
        scene_duration = duration / num_scenes
        
        for i in range(num_scenes):
            scene_start = i * scene_duration
            scene_end = (i + 1) * scene_duration
            
            scene_objects = []
            scene_actions = []
            action_id_counter = 1

            # Add a title/caption text object for the scene
            # Truncate description if too long for readability
            caption_text = description[:80] if len(description) > 80 else description
            if not caption_text:
                caption_text = f"Educational Animation - Scene {i+1}"
            
            # Add "Step X:" prefix for multi-scene videos
            if num_scenes > 1:
                caption_text = f"Step {i+1}: {caption_text}"
            
            title_obj_id = f"title_{i}"
            scene_objects.append({
                "id": title_obj_id,
                "type": "text",
                "params": {
                    "text": caption_text,
                    "color": "YELLOW",
                    "position": [0, 3.2, 0],  # Position at the top
                    "font_size": 30
                }
            })
            scene_actions.append({
                "id": f"act_{action_id_counter:03d}",
                "target_object_id": title_obj_id,
                "action_type": "write",
                "params": {"run_time": 1.5},
                "start_time": scene_start,
                "end_time": scene_start + 1.5
            })
            action_id_counter += 1
            
            # Add mathematical formulas if detected
            if formulas_to_add:
                for formula_idx, (formula_text, formula_name) in enumerate(formulas_to_add[:2]):  # Max 2 formulas per scene
                    formula_obj_id = f"formula_{i}_{formula_idx}"
                    # Position formulas prominently in the center
                    y_position = 0.5 - (formula_idx * 1.5)  # Stack formulas vertically in center
                    
                    scene_objects.append({
                        "id": formula_obj_id,
                        "type": "math_formula",
                        "params": {
                            "text": formula_text,
                            "color": "YELLOW",
                            "position": [0, y_position, 0],
                            "font_size": 48
                        }
                    })
                    scene_actions.append({
                        "id": f"act_{action_id_counter:03d}",
                        "target_object_id": formula_obj_id,
                        "action_type": "write",
                        "params": {"run_time": 2.0},
                        "start_time": scene_start + 2.0 + (formula_idx * 1.0),
                        "end_time": scene_start + 4.0 + (formula_idx * 1.0)
                    })
                    action_id_counter += 1
            
            # Detect specific mathematical functions
            function_name = None
            x_range = [-5, 5]
            if any(word in desc_lower for word in ["sin", "sine"]):
                function_name = "np.sin"
                x_range = [-3.14159, 3.14159]  # -π to π
            elif any(word in desc_lower for word in ["cos", "cosine"]):
                function_name = "np.cos"
                x_range = [-3.14159, 3.14159]
            elif any(word in desc_lower for word in ["tan", "tangent"]):
                function_name = "np.tan"
                x_range = [-1.5, 1.5]
            
            # Add graph with axes if mathematical function detected
            if "graph" in math_concepts and function_name:
                # Step 1: Add the graph
                scene_objects.append({
                    "id": f"graph_{i}",
                    "type": "graph",
                    "params": {
                        "function": function_name,
                        "x_range": x_range,
                        "color": colors[0] if colors else "BLUE"
                    }
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": f"graph_{i}",
                    "action_type": "create",
                    "params": {"run_time": 2.0},
                    "start_time": scene_start + 1.5,
                    "end_time": scene_start + 3.5
                })
                action_id_counter += 1
                
                # Step 2: Add label for the function
                func_label = "sin(x)" if "sin" in function_name else ("cos(x)" if "cos" in function_name else "tan(x)")
                label_obj_id = f"func_label_{i}"
                scene_objects.append({
                    "id": label_obj_id,
                    "type": "text",
                    "params": {
                        "text": f"y = {func_label}",
                        "color": "YELLOW",
                        "position": [-4, 2.5, 0],
                        "font_size": 36
                    }
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": label_obj_id,
                    "action_type": "write",
                    "params": {"run_time": 1.0},
                    "start_time": scene_start + 3.5,
                    "end_time": scene_start + 4.5
                })
                action_id_counter += 1
                
                # Step 3: Add explanation text for key properties
                if "sin" in function_name or "cos" in function_name:
                    explanation_text = "Range: [-1, 1], Period: 2π"
                elif "tan" in function_name:
                    explanation_text = "Asymptotes at x = ±π/2"
                else:
                    explanation_text = "Mathematical function"
                
                explanation_obj_id = f"explanation_{i}"
                scene_objects.append({
                    "id": explanation_obj_id,
                    "type": "text",
                    "params": {
                        "text": explanation_text,
                        "color": "GREEN",
                        "position": [0, -3, 0],
                        "font_size": 28
                    }
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": explanation_obj_id,
                    "action_type": "write",
                    "params": {"run_time": 1.5},
                    "start_time": scene_start + 4.5,
                    "end_time": scene_start + 6.0
                })
                action_id_counter += 1
            # Add standalone axes if no specific function but axes mentioned
            elif "axes" in math_concepts or "graph" in math_concepts:
                scene_objects.append({
                    "id": f"axes_{i}",
                    "type": "axis",
                    "params": {"x_range": [-5, 5], "y_range": [-5, 5], "color": colors[0] if colors else "WHITE"}
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": f"axes_{i}",
                    "action_type": "create",
                    "params": {"run_time": 1.5},
                    "start_time": scene_start,
                    "end_time": scene_start + 1.5
                })
                action_id_counter += 1
            
            # Add shapes mentioned in description
            for idx, shape in enumerate(shapes[:3]):  # Max 3 shapes per scene
                color = colors[idx % len(colors)]
                obj_id = f"{shape}_{i}_{idx}"
                
                # Position shapes in a pattern
                x_pos = (idx - 1) * 2
                y_pos = 0
                
                obj_params = {
                    "color": color,
                    "position": [x_pos, y_pos, 0]
                }
                
                if shape == "circle":
                    obj_params["radius"] = 1.0
                elif shape in ["square", "rectangle"]:
                    obj_params["side_length"] = 1.5
                
                scene_objects.append({
                    "id": obj_id,
                    "type": shape,
                    "params": obj_params
                })
                
                # Add create action first for this shape
                create_start = scene_start + 0.5 + (idx * 0.5)
                create_end = min(create_start + 1.0, scene_end)
                
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": obj_id,
                    "action_type": "create",
                    "params": {"run_time": create_end - create_start},
                    "start_time": create_start,
                    "end_time": create_end
                })
                action_id_counter += 1
                
                # Add a label for the shape
                shape_label_id = f"{shape}_label_{i}_{idx}"
                shape_name = shape.capitalize()
                scene_objects.append({
                    "id": shape_label_id,
                    "type": "text",
                    "params": {
                        "text": f"{shape_name}",
                        "color": "WHITE",
                        "position": [x_pos, y_pos - 1.5, 0],
                        "font_size": 24
                    }
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": shape_label_id,
                    "action_type": "fade_in",
                    "params": {"run_time": 0.5},
                    "start_time": create_end,
                    "end_time": create_end + 0.5
                })
                action_id_counter += 1
                
                # Add the main action for this shape
                for action_type in actions:
                    if action_type == "create":
                        continue  # Already added
                    
                    action_start = create_end + 0.2
                    action_end = min(action_start + 2.0, scene_end - 0.5)
                    
                    if action_end <= action_start:
                        break  # No time left
                    
                    action_params = {"run_time": action_end - action_start}
                    
                    if action_type == "scale":
                        action_params["scale_factor"] = 1.5 if "grow" in desc_lower or "expand" in desc_lower else 0.5
                    elif action_type == "move_to":
                        # Move across screen - determine direction from description
                        if "left" in desc_lower:
                            action_params["position"] = [-4, y_pos, 0]
                        elif "right" in desc_lower:
                            action_params["position"] = [4, y_pos, 0]
                        elif "up" in desc_lower:
                            action_params["position"] = [x_pos, 3, 0]
                        elif "down" in desc_lower:
                            action_params["position"] = [x_pos, -3, 0]
                        else:
                            # Default: move across screen from left to right
                            action_params["position"] = [4, y_pos, 0]
                    elif action_type == "rotate":
                        action_params["angle"] = 3.14159  # 180 degrees in radians
                    
                    scene_actions.append({
                        "id": f"act_{action_id_counter:03d}",
                        "target_object_id": obj_id,
                        "action_type": action_type,
                        "params": action_params,
                        "start_time": action_start,
                        "end_time": action_end
                    })
                    action_id_counter += 1
                    
                    # Only add one main action per object (first detected)
                    break
            
            # Add text labels from description only if explicitly mentioned
            text_added = False
            if i == 0 and ("text" in desc_lower or "write" in desc_lower or "hello" in desc_lower or "word" in desc_lower):
                # Extract text to display
                if "hello world" in desc_lower:
                    text_content = "Hello World"
                elif "text" in desc_lower:
                    # Try to extract what text to show
                    text_content = description[:50] if len(description) <= 50 else description[:47] + "..."
                else:
                    text_content = description[:50] if len(description) <= 50 else description[:47] + "..."
                
                scene_objects.append({
                    "id": "title_text",
                    "type": "text",
                    "params": {
                        "text": text_content,
                        "position": [0, 0, 0],
                        "color": colors[0] if colors else "WHITE",
                        "font_size": 48
                    }
                })
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": "title_text",
                    "action_type": "write",
                    "params": {"run_time": 2.0},
                    "start_time": scene_start,
                    "end_time": scene_start + 2.0
                })
                action_id_counter += 1
                text_added = True
            
            # If no shapes, math concepts, or text detected, add default visualization
            if not shapes and not math_concepts and not text_added:
                default_obj = {
                    "id": f"default_shape_{i}",
                    "type": "circle",
                    "params": {
                        "radius": 1.5,
                        "color": colors[i % len(colors)],
                        "position": [0, 0, 0]
                    }
                }
                scene_objects.append(default_obj)
                scene_actions.append({
                    "id": f"act_{action_id_counter:03d}",
                    "target_object_id": f"default_shape_{i}",
                    "action_type": actions[0] if actions else "create",
                    "params": {"run_time": 2.0},
                    "start_time": scene_start + 1.0,
                    "end_time": scene_start + 3.0
                })
                action_id_counter += 1
            
            scenes.append({
                "scene_id": f"scene_{i+1:03d}",
                "title": f"Scene {i+1}: {description[:30]}",
                "description": description,
                "start_time": scene_start,
                "end_time": scene_end,
                "objects": scene_objects,
                "actions": scene_actions
            })
        
        return {"scenes": scenes}


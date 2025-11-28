"""
Tests for the scene planner service.

Tests preparation and normalization of animation plans for Manim rendering.
"""

import pytest
import math

from app.models import AnimationPlan, SceneInstruction, AnimationObject, AnimationAction
from app.services.scene_planner import (
    prepare_plan_for_manim,
    _prepare_object,
    _prepare_action,
    _prepare_graph_params,
    _normalize_position,
    validate_object_references,
    DEFAULT_OBJECT_PARAMS
)


class TestScenePlanner:
    """Test suite for scene planner functionality."""
    
    def test_prepare_object_fills_defaults(self):
        """Test that object preparation fills in default parameters."""
        # Create a minimal circle object
        obj = AnimationObject(
            id="circle1",
            type="circle",
            params={}  # No parameters
        )
        
        prepared = _prepare_object(obj)
        
        # Should have default parameters
        assert "radius" in prepared.params
        assert "color" in prepared.params
        assert "position" in prepared.params
        assert prepared.params["radius"] == 1.0
        assert prepared.params["color"] == "BLUE"
    
    def test_prepare_object_preserves_custom_params(self):
        """Test that custom parameters are not overwritten."""
        obj = AnimationObject(
            id="circle1",
            type="circle",
            params={"radius": 2.5, "color": "RED"}
        )
        
        prepared = _prepare_object(obj)
        
        # Custom params should be preserved
        assert prepared.params["radius"] == 2.5
        assert prepared.params["color"] == "RED"
    
    def test_prepare_graph_params_normalizes_functions(self):
        """Test that graph function names are normalized."""
        params = {
            "function": "sin",
            "x_range": [-3.14, 3.14]
        }
        
        normalized = _prepare_graph_params(params)
        
        # Should convert to numpy function
        assert normalized["function"] == "np.sin"
        assert isinstance(normalized["x_range"], list)
        assert len(normalized["x_range"]) == 2
    
    def test_prepare_graph_params_wraps_expressions(self):
        """Test that simple expressions are wrapped in lambda."""
        params = {
            "function": "x**2"
        }
        
        normalized = _prepare_graph_params(params)
        
        # Should wrap in lambda
        assert "lambda" in normalized["function"]
    
    def test_normalize_position_from_list(self):
        """Test position normalization from list."""
        position = [1, 2]
        
        normalized = _normalize_position(position)
        
        assert normalized == [1.0, 2.0, 0.0]  # Z coordinate added
    
    def test_normalize_position_from_dict(self):
        """Test position normalization from dict."""
        position = {"x": 1, "y": 2, "z": 3}
        
        normalized = _normalize_position(position)
        
        assert normalized == [1.0, 2.0, 3.0]
    
    def test_normalize_position_handles_incomplete_dict(self):
        """Test position normalization with incomplete dict."""
        position = {"x": 1}  # Missing y and z
        
        normalized = _normalize_position(position)
        
        assert normalized == [1.0, 0.0, 0.0]
    
    def test_prepare_action_fills_runtime(self):
        """Test that action preparation fills in run_time from timing."""
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",
            action_type="create",
            params={},
            start_time=0.0,
            end_time=2.5
        )
        
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[],
            actions=[]
        )
        
        prepared = _prepare_action(action, scene)
        
        # Should calculate run_time from duration
        assert "run_time" in prepared.params
        assert prepared.params["run_time"] == 2.5
    
    def test_prepare_action_converts_degrees_to_radians(self):
        """Test that rotate actions convert degrees to radians."""
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",
            action_type="rotate",
            params={"angle": 180},  # Degrees
            start_time=0.0,
            end_time=1.0
        )
        
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[],
            actions=[]
        )
        
        prepared = _prepare_action(action, scene)
        
        # Should convert to radians
        assert prepared.params["angle"] == pytest.approx(math.pi, abs=0.01)
    
    def test_prepare_plan_for_manim_complete(self):
        """Test complete plan preparation."""
        # Create a simple plan
        obj = AnimationObject(id="obj1", type="circle", params={})
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",
            action_type="create",
            params={},
            start_time=0.0,
            end_time=2.0
        )
        scene = SceneInstruction(
            scene_id="s1",
            title="Test Scene",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[obj],
            actions=[action]
        )
        plan = AnimationPlan(
            plan_id="plan1",
            description="Test plan",
            total_duration=10.0,
            scenes=[scene]
        )
        
        # Prepare the plan
        prepared = prepare_plan_for_manim(plan)
        
        # Check that defaults were filled
        assert "radius" in prepared.scenes[0].objects[0].params
        assert "run_time" in prepared.scenes[0].actions[0].params
    
    def test_validate_object_references_valid(self):
        """Test validation with valid object references."""
        obj = AnimationObject(id="obj1", type="circle", params={})
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",  # Valid reference
            action_type="create",
            params={},
            start_time=0.0,
            end_time=2.0
        )
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[obj],
            actions=[action]
        )
        plan = AnimationPlan(
            plan_id="plan1",
            description="Test",
            total_duration=10.0,
            scenes=[scene]
        )
        
        assert validate_object_references(plan) is True
    
    def test_validate_object_references_invalid(self):
        """Test validation with invalid object references."""
        obj = AnimationObject(id="obj1", type="circle", params={})
        action = AnimationAction(
            id="act1",
            target_object_id="nonexistent",  # Invalid reference
            action_type="create",
            params={},
            start_time=0.0,
            end_time=2.0
        )
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[obj],
            actions=[action]
        )
        plan = AnimationPlan(
            plan_id="plan1",
            description="Test",
            total_duration=10.0,
            scenes=[scene]
        )
        
        assert validate_object_references(plan) is False
    
    def test_all_default_object_types_have_params(self):
        """Test that all default object types have parameters defined."""
        required_types = [
            "circle", "square", "rectangle", "triangle",
            "text", "math_formula", "axis", "graph",
            "vector", "arrow", "line", "bar"
        ]
        
        for obj_type in required_types:
            assert obj_type in DEFAULT_OBJECT_PARAMS, f"Missing defaults for {obj_type}"
            assert isinstance(DEFAULT_OBJECT_PARAMS[obj_type], dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

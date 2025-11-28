"""
Tests for the text parser service.

Tests the conversion of natural language to AnimationPlan objects.
"""

import pytest
from unittest.mock import Mock, patch

from app.models import VideoRequest, AnimationPlan
from app.services.text_parser import (
    parse_description_to_plan,
    _parse_json_robustly,
    _normalize_timing,
    _validate_action_timings,
    _emergency_fallback_plan
)
from app.clients.llm_client import LLMClient


class TestTextParser:
    """Test suite for text parsing functionality."""
    
    def test_parse_description_with_valid_json(self):
        """Test parsing when LLM returns valid JSON."""
        # Create a mock LLM client
        mock_llm = Mock(spec=LLMClient)
        mock_llm.generate_plan_outline.return_value = '''
        {
            "scenes": [
                {
                    "scene_id": "scene_001",
                    "title": "Test Scene",
                    "description": "A test scene",
                    "start_time": 0.0,
                    "end_time": 10.0,
                    "objects": [
                        {
                            "id": "obj_1",
                            "type": "circle",
                            "params": {"radius": 1.0, "color": "BLUE"}
                        }
                    ],
                    "actions": [
                        {
                            "id": "act_1",
                            "target_object_id": "obj_1",
                            "action_type": "create",
                            "params": {},
                            "start_time": 0.0,
                            "end_time": 2.0
                        }
                    ]
                }
            ]
        }
        '''
        
        # Create a video request
        request = VideoRequest(
            description="Test description",
            duration_seconds=10,
            difficulty="basic"
        )
        
        # Parse the description
        plan = parse_description_to_plan(request, mock_llm)
        
        # Assertions
        assert isinstance(plan, AnimationPlan)
        assert len(plan.scenes) == 1
        assert plan.scenes[0].title == "Test Scene"
        assert len(plan.scenes[0].objects) == 1
        assert len(plan.scenes[0].actions) == 1
        assert plan.scenes[0].objects[0].type == "circle"
    
    def test_parse_description_with_malformed_json(self):
        """Test parsing when LLM returns malformed JSON (should use fallback)."""
        mock_llm = Mock(spec=LLMClient)
        mock_llm.generate_plan_outline.return_value = "This is not JSON at all!"
        
        request = VideoRequest(
            description="Test",
            duration_seconds=10
        )
        
        # Should not raise, should use emergency fallback
        plan = parse_description_to_plan(request, mock_llm)
        
        assert isinstance(plan, AnimationPlan)
        assert len(plan.scenes) >= 1  # Fallback has at least one scene
    
    def test_parse_json_with_markdown_code_blocks(self):
        """Test JSON parsing when wrapped in markdown code blocks."""
        json_with_markdown = '''```json
        {
            "scenes": []
        }
        ```'''
        
        result = _parse_json_robustly(json_with_markdown)
        
        assert "scenes" in result
        assert isinstance(result["scenes"], list)
    
    def test_parse_json_with_trailing_commas(self):
        """Test JSON parsing with trailing commas."""
        json_with_commas = '''
        {
            "scenes": [
                {"id": "1",},
            ],
        }
        '''
        
        result = _parse_json_robustly(json_with_commas)
        
        assert "scenes" in result
    
    def test_normalize_timing_within_tolerance(self):
        """Test that timing within tolerance is not changed."""
        # Create a plan with duration close to target
        request = VideoRequest(description="Test", duration_seconds=10)
        
        from app.models import SceneInstruction, AnimationObject, AnimationAction
        
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=9.0,  # 9 seconds, within 20% of 10
            objects=[],
            actions=[]
        )
        
        plan = AnimationPlan(
            plan_id="test",
            description="Test",
            total_duration=9.0,
            scenes=[scene]
        )
        
        normalized = _normalize_timing(plan, 10)
        
        # Should not change significantly
        assert normalized.total_duration == 9.0  # Within tolerance, not scaled
    
    def test_normalize_timing_scales_when_needed(self):
        """Test that timing is scaled when outside tolerance."""
        from app.models import SceneInstruction
        
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=5.0,  # Too short (50% of target)
            objects=[],
            actions=[]
        )
        
        plan = AnimationPlan(
            plan_id="test",
            description="Test",
            total_duration=5.0,
            scenes=[scene]
        )
        
        normalized = _normalize_timing(plan, 20)  # Target 20 seconds
        
        # Should be scaled to 20 seconds
        assert normalized.total_duration == 20.0
        assert normalized.scenes[0].end_time == 20.0
    
    def test_validate_action_timings_clamps_actions(self):
        """Test that action timings are clamped to scene boundaries."""
        from app.models import SceneInstruction, AnimationObject, AnimationAction
        
        obj = AnimationObject(id="obj1", type="circle", params={})
        
        # Action that extends beyond scene
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",
            action_type="create",
            params={},
            start_time=0.0,
            end_time=15.0  # Beyond scene end of 10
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
            plan_id="test",
            description="Test",
            total_duration=10.0,
            scenes=[scene]
        )
        
        validated = _validate_action_timings(plan)
        
        # Action should be clamped
        assert validated.scenes[0].actions[0].end_time == 10.0
    
    def test_emergency_fallback_plan_structure(self):
        """Test that emergency fallback produces valid structure."""
        fallback = _emergency_fallback_plan()
        
        assert "scenes" in fallback
        assert len(fallback["scenes"]) >= 1
        
        scene = fallback["scenes"][0]
        assert "scene_id" in scene
        assert "objects" in scene
        assert "actions" in scene
        assert len(scene["objects"]) >= 1
        assert len(scene["actions"]) >= 1


class TestLLMIntegration:
    """Test LLM client integration with text parser."""
    
    def test_parse_with_sine_wave_description(self):
        """Test parsing a sine wave description using LLM fallback."""
        from app.config import Settings
        
        settings = Settings(LLM_API_KEY=None, LLM_API_URL=None)
        llm_client = LLMClient(settings)
        
        request = VideoRequest(
            description="Show a sine wave with amplitude and period labeled",
            duration_seconds=30
        )
        
        plan = parse_description_to_plan(request, llm_client)
        
        assert isinstance(plan, AnimationPlan)
        assert len(plan.scenes) >= 1
        # Should detect sine wave from description
        assert plan.total_duration > 0
    
    def test_parse_with_pythagoras_description(self):
        """Test parsing Pythagoras theorem description."""
        from app.config import Settings
        
        settings = Settings()
        llm_client = LLMClient(settings)
        
        request = VideoRequest(
            description="Demonstrate Pythagoras theorem with a right triangle and squares",
            duration_seconds=40
        )
        
        plan = parse_description_to_plan(request, llm_client)
        
        assert isinstance(plan, AnimationPlan)
        assert len(plan.scenes) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

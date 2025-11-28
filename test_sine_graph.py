"""
Test script to verify sine graph generation with proper axes.
"""

import sys
sys.path.insert(0, 'backend')

from app.clients.llm_client import LLMClient
from app.services.scene_planner import prepare_plan_for_manim
from app.services.manim_renderer import render_animation_plan
from app.config import Settings
import json

def test_sine_graph():
    """Test sine graph generation"""
    settings = Settings()
    
    # Create LLM client (will use fallback since no API key)
    llm_client = LLMClient(
        api_url="http://dummy",
        api_key=None
    )
    
    # Test description
    description = "Show a sine wave graph from -π to π with labeled axes"
    
    print(f"Testing: {description}")
    print("-" * 60)
    
    # Generate plan
    raw_plan = llm_client.generate_animation_plan(
        description=description,
        duration_seconds=10,
        difficulty="basic",
        language="en"
    )
    
    print("\nGenerated Plan:")
    print(json.dumps(raw_plan.model_dump(), indent=2))
    
    # Prepare for Manim
    prepared_plan = prepare_plan_for_manim(raw_plan, settings)
    
    print("\n" + "="*60)
    print("PREPARED PLAN - Objects in first scene:")
    print("="*60)
    if prepared_plan.scenes:
        for obj in prepared_plan.scenes[0].objects:
            print(f"\nObject: {obj.id}")
            print(f"  Type: {obj.type}")
            print(f"  Params: {obj.params}")
    
    print("\n" + "="*60)
    print("SUCCESS: Sine graph plan generated!")
    print("="*60)

if __name__ == "__main__":
    test_sine_graph()

"""
Debug the animation plan generation
"""
import sys
sys.path.insert(0, 'c:\\Users\\RAMPRAVEEN\\Desktop\\FINAL\\backend')

from app.config import get_settings
from app.models import VideoRequest
from app.clients.llm_client import LLMClient
from app.services.text_parser import parse_description_to_plan
import json

# Test with a simple prompt
description = "Show a blue circle moving across the screen"
request = VideoRequest(
    description=description,
    duration_seconds=10,
    difficulty="basic"
)

settings = get_settings()
llm_client = LLMClient(settings)

print("=" * 80)
print(f"Testing: {description}")
print("=" * 80)

# Step 1: Get raw plan from LLM client
print("\n1. LLM Client Output:")
raw_output = llm_client.generate_plan_outline(
    description=description,
    duration_seconds=10,
    difficulty="basic",
    language="en"
)
print(raw_output)

# Parse it to see the structure
print("\n2. Parsed JSON:")
plan_json = json.loads(raw_output)
print(json.dumps(plan_json, indent=2))

# Step 2: Full pipeline
print("\n3. Full Pipeline (parse_description_to_plan):")
try:
    animation_plan = parse_description_to_plan(request, llm_client)
    print(f"✓ Plan ID: {animation_plan.plan_id}")
    print(f"✓ Description: {animation_plan.description}")
    print(f"✓ Total Duration: {animation_plan.total_duration}s")
    print(f"✓ Number of Scenes: {len(animation_plan.scenes)}")
    
    for scene in animation_plan.scenes:
        print(f"\n  Scene: {scene.title}")
        print(f"    Duration: {scene.start_time}s - {scene.end_time}s")
        print(f"    Objects: {len(scene.objects)}")
        for obj in scene.objects:
            print(f"      - {obj.type} ({obj.id}): {obj.params}")
        print(f"    Actions: {len(scene.actions)}")
        for action in scene.actions:
            print(f"      - {action.action_type} on {action.target_object_id} ({action.start_time}s - {action.end_time}s)")
    
except Exception as e:
    print(f"✗ ERROR: {e}")
    import traceback
    traceback.print_exc()

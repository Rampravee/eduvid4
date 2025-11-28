"""Test script to debug plan generation."""
import sys
sys.path.insert(0, "backend")

from app.clients.llm_client import LLMClient
from app.config import get_settings
import json

# Create LLM client
settings = get_settings()
llm_client = LLMClient(settings)

# Test plan generation
description = "Show a red square"
raw_plan = llm_client.generate_plan_outline(
    description=description,
    duration_seconds=8,
    difficulty="basic",
    language="en"
)

print("=== RAW PLAN OUTPUT ===")
print(raw_plan)
print("\n=== PARSED PLAN ===")
plan_dict = json.loads(raw_plan)
print(json.dumps(plan_dict, indent=2))

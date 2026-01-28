import sys
import os
import json
import time

# Adjust path to import from src
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from mcp_server.server import list_skills, get_skill_details, execute_skill_tool
from mcp_server.skills.registry import SkillRegistry

def create_dummy_skill():
    content = """
from .base import BaseSkill
class DummySkill(BaseSkill):
    @property
    def name(self): return "dummy_skill"
    @property
    def description(self): return "Dynamically loaded skill"
    def get_tools(self): return []
"""
    path = os.path.join(os.path.dirname(__file__), "src", "mcp_server", "skills", "dummy.py")
    with open(path, "w") as f:
        f.write(content)
    return path

def run_verification():
    print("--- 1. Verification: Introspection (JSON Schema) ---")
    details_json = get_skill_details("ticket_management")
    try:
        details = json.loads(details_json)
        print("✅ get_skill_details returned valid JSON.")
        
        # Check if tools are list of objects with schemas
        tools = details.get("tools", [])
        if tools and "inputSchema" in tools[0]:
            print(f"✅ Tool '{tools[0]['name']}' has inputSchema: {json.dumps(tools[0]['inputSchema'])[:50]}...")
        else:
            print("❌ InputSchema missing from tools.")
    except json.JSONDecodeError:
        print("❌ get_skill_details did NOT return JSON.")
        print(details_json)

    print("\n--- 2. Verification: Orchestrator ---")
    skills = list_skills()
    skill_names = [s['name'] for s in skills]
    if "orchestrator" in skill_names:
        print("✅ Orchestrator skill found in list.")
    else:
        print("❌ Orchestrator skill MISSING.")

    print("\n--- 3. Verification: Dynamic Loading ---")
    # Create a dummy skill file
    dummy_path = create_dummy_skill()
    print(f"Created dummy skill at {dummy_path}")
    
    # Instantiate new registry to trigger loading
    # Note: In a real server, we might need to reload the module or restart.
    # Here, since we are importing for the first time or re-instantiating, let's see.
    # Since 'mcp_server.skills.registry' is already imported, we might need to reload it?
    # Or just creating a new SkillRegistry instance will re-scan the directory.
    
    # Wait a moment for file system
    time.sleep(1)
    
    new_registry = SkillRegistry()
    loaded_skills = [s['name'] for s in new_registry.list_skills()]
    
    if "dummy_skill" in loaded_skills:
        print("✅ Dummy skill successfully dynamically loaded!")
    else:
        print("❌ Dummy skill NOT loaded. Detected:", loaded_skills)
        
    # Cleanup
    try:
        os.remove(dummy_path)
        print("Cleanup: Removed dummy skill.")
    except:
        pass

if __name__ == "__main__":
    run_verification()

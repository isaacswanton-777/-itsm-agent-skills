import os
import importlib.util
import inspect
from typing import Dict, List, Optional, Any
from .base import BaseSkill
from .tickets import TicketSkill
from .classifier import ClassifierSkill
from .resolver import ResolverSkill
from .orchestrator import OrchestratorSkill

class SkillRegistry:
    def __init__(self):
        self.skills: Dict[str, BaseSkill] = {}
        self._register_default_skills()
        self._load_dynamic_skills()

    def _register_default_skills(self):
        # We can keep these for now, or rely entirely on dynamic loading if we moved them to separate files.
        # For safety/bootstrap, we might keep explicit registration or move to dynamic.
        # Let's keep explicit + dynamic.
        self.register_skill(TicketSkill())
        self.register_skill(ClassifierSkill())
        self.register_skill(ResolverSkill())
        self.register_skill(OrchestratorSkill())

    def _load_dynamic_skills(self):
        """
        Dynamically load skills from the current directory.
        Allows adding new skill *.py files without editing the registry.
        """
        current_dir = os.path.dirname(__file__)
        for filename in os.listdir(current_dir):
            if filename.endswith(".py") and filename not in ["__init__.py", "base.py", "registry.py", "introspection.py"]:
                module_name = filename[:-3]
                file_path = os.path.join(current_dir, filename)
                
                try:
                    spec = importlib.util.spec_from_file_location(f"mcp_server.skills.{module_name}", file_path)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Find BaseSkill subclasses
                        for name, obj in inspect.getmembers(module):
                            if inspect.isclass(obj) and issubclass(obj, BaseSkill) and obj is not BaseSkill:
                                # Instantiate and register
                                try:
                                    skill_instance = obj()
                                    # Avoid re-registering if already likely registered manually (optional check)
                                    if skill_instance.name not in self.skills:
                                        self.register_skill(skill_instance)
                                        # print(f"Loaded dynamic skill: {skill_instance.name}")
                                except Exception as e:
                                    pass # print(f"Error instantiating {name}: {e}")
                except Exception as e:
                    pass # print(f"Error loading module {module_name}: {e}")

    def register_skill(self, skill: BaseSkill):
        self.skills[skill.name] = skill

    def get_skill(self, skill_name: str) -> Optional[BaseSkill]:
        return self.skills.get(skill_name)

    def list_skills(self) -> List[Dict[str, str]]:
        return [
            {"name": s.name, "description": s.description}
            for s in self.skills.values()
        ]

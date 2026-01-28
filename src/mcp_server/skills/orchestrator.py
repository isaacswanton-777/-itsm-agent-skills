import os
from typing import List, Any
from .base import BaseSkill

class OrchestratorSkill(BaseSkill):
    def __init__(self):
        super().__init__()
        self.prompt_path = os.path.join("src", "skills", "orchestrator.md")
        self._load_prompt()

    def _load_prompt(self):
        if not os.path.exists(self.prompt_path):
             # Try absolute path just in case CWD is different
             self.prompt_path = os.path.join(os.path.dirname(__file__), "..", "..", "skills", "orchestrator.md")

    @property
    def name(self) -> str:
        return "orchestrator"

    @property
    def description(self) -> str:
        return "Supervises and routes tasks to specialized agents (skills)."

    def get_tools(self) -> List[Any]:
        return [self.analyze_request]

    def analyze_request(self, user_request: str) -> str:
        """
        Analyze a user request and determine which skill or action to take next.
        """
        try:
            with open(self.prompt_path, "r") as f:
                prompt_content = f.read()
            return f"Use this system prompt to analyze the request:\n\n{prompt_content}\n\nUser Request: {user_request}"
        except Exception as e:
            return f"Error loading orchestrator prompt: {e}"

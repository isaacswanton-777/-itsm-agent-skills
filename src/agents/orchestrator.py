from .base import Agent, LLMConfig
from typing import List, Dict, Any
import os

class OrchestratorAgent(Agent):
    def __init__(self, config: LLMConfig):
        super().__init__(name="Orchestrator", role="ITSM Workflow Manager", config=config, skill_name="orchestrator")
        self.load_registry()

    def load_registry(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        registry_path = os.path.join(base_dir, "skills", "skills.md")
        try:
            with open(registry_path, "r", encoding="utf-8") as f:
                self.registry_content = f.read()
        except FileNotFoundError:
            print(f"Warning: Registry file not found: {registry_path}")
            self.registry_content = ""

    def system_prompt(self) -> str:
        base_prompt = super().system_prompt()
        if self.registry_content:
            return f"{base_prompt}\n\n{self.registry_content}"
        return base_prompt

    def plan(self, ticket: Dict[str, Any]) -> str:
        """
        Decide what to do next with a ticket.
        Returns a string indicating the next action: 'CLASSIFY', 'RESOLVE', or 'done'.
        """
        task = (
            f"Ticket: {ticket}\n\n"
            "Analyze the ticket state.\n"
            "If the ticket has no category or category is None, output 'CLASSIFY'.\n"
            "If the ticket is open or in_progress and has a category, output 'RESOLVE'.\n"
            "If the ticket is closed or resolved, output 'DONE'.\n"
            "Output ONLY the action word."
        )
        response = self.run(task)
        action = response.strip().upper()
        # Fallback simple logic if LLM is verbose
        if "CLASSIFY" in action: return "CLASSIFY"
        if "RESOLVE" in action: return "RESOLVE"
        if "DONE" in action: return "DONE"
        return "DONE"

import os
from typing import List, Any
from .base import BaseSkill

class ClassifierSkill(BaseSkill):
    def __init__(self):
        super().__init__()
        self.prompt_path = os.path.join("src", "skills", "classifier.md")
        self._load_prompt()

    def _load_prompt(self):
        # In a real system, this might load the content. 
        # For now, we just verify the path exists or hold the path.
        if not os.path.exists(self.prompt_path):
             # Try absolute path just in case CWD is different
             self.prompt_path = os.path.join(os.path.dirname(__file__), "..", "..", "skills", "classifier.md")

    @property
    def name(self) -> str:
        return "ticket_classifier"

    @property
    def description(self) -> str:
        return "Analyzes ticket content to assign category and priority."

    def get_tools(self) -> List[Any]:
        return [self.classify_ticket]

    def classify_ticket(self, ticket_description: str) -> str:
        """
        Classify a ticket based on its description. 
        Returns guidance on how to classify it (simulated).
        In a full agentic system, this would invoke an LLM with the system prompt 'classifier.md'.
        """
        # NOTE: Since this is an MCP tool, we returning the INSTRUCTION or PROMPT 
        # so the model calling this tool knows how to behave, 
        # OR we simulate the result.
        
        # However, the user's intent with "Skills Architecture" often implies 
        # the MODEL (User of MCP) is the one executing the skill.
        # But here validly, we might want to return the prompt so the model can use it.
        
        # Let's read the markdown file and return it as context
        try:
            with open(self.prompt_path, "r") as f:
                prompt_content = f.read()
            return f"Use this system prompt to classify the ticket:\n\n{prompt_content}\n\nTicket Description: {ticket_description}"
        except Exception as e:
            return f"Error loading classifier prompt: {e}"

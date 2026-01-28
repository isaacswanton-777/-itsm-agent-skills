import os
from typing import List, Any
from .base import BaseSkill

class ResolverSkill(BaseSkill):
    def __init__(self):
        super().__init__()
        self.prompt_path = os.path.join("src", "skills", "resolver.md")
        # Adjust path if needed dynamically in _load_prompt

    @property
    def name(self) -> str:
        return "ticket_resolver"

    @property
    def description(self) -> str:
        return "Generates a resolution or follow-up question for a support ticket."

    def get_tools(self) -> List[Any]:
        return [self.resolve_ticket]

    def resolve_ticket(self, ticket_details: str) -> str:
        """
        Generate a resolution for the ticket.
        """
        # Similar logic: Load the specific prompt to guide the model
        path = os.path.join(os.path.dirname(__file__), "..", "..", "skills", "resolver.md")
        try:
            with open(path, "r") as f:
                prompt_content = f.read()
            return f"Use this system prompt to resolve the ticket:\n\n{prompt_content}\n\nTicket Details: {ticket_details}"
        except Exception as e:
            return f"Error loading resolver prompt: {e}"

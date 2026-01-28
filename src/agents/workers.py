from .base import Agent, LLMConfig
import json

class ClassificationAgent(Agent):
    def __init__(self, config: LLMConfig):
        super().__init__(name="Classifier", role="Ticket Classifier", config=config, skill_name="classifier")

    def classify(self, title: str, description: str) -> dict:
        task = f"Title: {title}\nDescription: {description}\n\nPlease classify this ticket."
        response = self.run(task)
        # Basic parsing (robustness would need better error handling)
        try:
            # Find the first { and last }
            start = response.find("{")
            end = response.rfind("}") + 1
            if start != -1 and end != -1:
                json_str = response[start:end]
                return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing classification response: {e}")
        
        return {"category": "Other", "priority": "medium"}

class ResolutionAgent(Agent):
    def __init__(self, config: LLMConfig):
        super().__init__(name="Resolver", role="Support Engineer", config=config, skill_name="resolver")

    def resolve(self, ticket: dict) -> str:
        task = (
            f"Ticket ID: {ticket.get('id')}\n"
            f"Title: {ticket.get('title')}\n"
            f"Description: {ticket.get('description')}\n"
            f"Category: {ticket.get('category')}\n"
            f"Current Status: {ticket.get('status')}\n\n"
            "Please provide a resolution comment or a next step."
        )
        return self.run(task)

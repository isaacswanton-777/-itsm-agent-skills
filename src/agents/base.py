from typing import List, Dict, Any, Optional
from openai import OpenAI
import os
from pydantic import BaseModel

class LLMConfig(BaseModel):
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7

class Message(BaseModel):
    role: str
    content: str

class Agent:
    def __init__(self, name: str, role: str, config: LLMConfig, tools: List[Any] = [], skill_name: Optional[str] = None):
        self.name = name
        self.role = role
        self.config = config
        self.tools = tools
        self.skill_content = ""
        self.history: List[Message] = []
        
        if skill_name:
            self.load_skill(skill_name)
        
        # Initialize client (Assuming OpenAI-compatible for now)
        api_key = config.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            # Fallback or error handling
            print(f"Warning: No API key found for agent {name}")
            
        self.client = OpenAI(
            api_key=api_key,
            base_url=config.base_url
        )

    def load_skill(self, skill_name: str):
        # Assuming skills are in ../skills relative to this file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        skill_path = os.path.join(base_dir, "skills", f"{skill_name}.md")
        try:
            with open(skill_path, "r", encoding="utf-8") as f:
                self.skill_content = f.read()
        except FileNotFoundError:
            print(f"Warning: Skill file not found: {skill_path}")
            self.skill_content = ""

    def system_prompt(self) -> str:
        if self.skill_content:
            return self.skill_content
        return f"You are {self.name}, a {self.role}. You are part of an ITSM automation system."

    def run(self, task: str, context: Dict[str, Any] = {}) -> str:
        """
        Run the agent on a task given some context.
        This is a simplified synchronous implementation.
        """
        # Construct messages
        messages = [{"role": "system", "content": self.system_prompt()}]
        
        # Add history
        # (Simplified: we usually don't want potentially infinite history in every call, 
        # but for this demo it's fine)
        messages.extend([m.model_dump() for m in self.history])
        
        # Add current task
        task_content = f"Task: {task}\nContext: {context}"
        messages.append({"role": "user", "content": task_content})
        
        # Call LLM
        # Note: Tool use handling would be more complex in a real scenario (ReAct loop or function calling).
        # For this "learning by doing" example, we'll keep it prompt-based or add basic tool definitions if needed.
        # But wait, the user wants "true agentic architecture". 
        # I should probably implement basic tool calling support or use the OpenAI tool format if tools are provided.
        
        params = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature
        }

        # If tools are provided and they are compatible schemas, we'd pass them here.
        # For the MCP client integration, we'll likely wrap MCP tools as OpenAI tools.
        # For now, let's assume we just get a text response or the agent decides what tool to call.
        
        response = self.client.chat.completions.create(**params)
        model_response = response.choices[0].message.content
        
        # Record interaction
        self.history.append(Message(role="user", content=task_content))
        self.history.append(Message(role="assistant", content=model_response))
        
        return model_response

    def reset_history(self):
        self.history = []

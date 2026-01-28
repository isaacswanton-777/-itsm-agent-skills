from abc import ABC, abstractmethod
from typing import List, Any, Dict

class BaseSkill(ABC):
    def __init__(self):
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """The name of the skill."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """A brief description of what this skill does."""
        pass

    @abstractmethod
    def get_tools(self) -> List[Any]:
        """
        Return a list of tools (functions) that this skill provides.
        The server will inspect these to generate the MCP tool schemas.
        """
        pass

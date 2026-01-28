import inspect
import typing
from pydantic import BaseModel
from typing import get_type_hints, Any, Dict, List, get_origin, get_args

def get_type_name(t: Any) -> str:
    """Helper to get JSON schema type name from a Python type."""
    if t == str:
        return "string"
    elif t == int:
        return "integer"
    elif t == float:
        return "number"
    elif t == bool:
        return "boolean"
    elif t == type(None):
        return "null"
    elif get_origin(t) == list or get_origin(t) == List:
        return "array"
    # Basic fallback
    return "string"

def generate_tool_schema(func: Any) -> Dict[str, Any]:
    """
    Generates a simple JSON schema for a Python function's arguments.
    This mimics what MCP/OpenAI function calling expects.
    """
    sig = inspect.signature(func)
    type_hints = get_type_hints(func)
    
    properties = {}
    required = []
    
    for param_name, param in sig.parameters.items():
        if param_name == "self":
            continue
            
        param_type = type_hints.get(param_name, str) # Default to string if no hint
        
        # Handle Pydantic models if used as args (unlikely in simple tools) 
        # or simple types.
        
        # Basic JSON Schema generation
        prop_schema = {"type": get_type_name(param_type)}
        
        # Handle Literal for enums
        if get_origin(param_type) == typing.Literal:
            prop_schema["type"] = "string"
            prop_schema["enum"] = list(get_args(param_type))
            
        # Handle Description from docstring (simplified)
        # We're not parsing docstrings per-param yet, but we could.
        
        properties[param_name] = prop_schema
        
        if param.default == inspect.Parameter.empty:
            required.append(param_name)
            
    schema = {
        "name": func.__name__,
        "description": inspect.getdoc(func) or "",
        "inputSchema": {
            "type": "object",
            "properties": properties,
            "required": required
        }
    }
    
    # Handle optional attributes like specific FastMCP fields if needed
    return schema

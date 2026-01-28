from mcp.server.fastmcp import FastMCP
from typing import List, Optional, Any, Dict
import json
from .skills.registry import SkillRegistry

# Initialize FastMCP server
mcp = FastMCP("Ticketing System (Skills Architecture)")
registry = SkillRegistry()

# --- Dispatcher Tools ---

@mcp.tool()
def list_skills() -> List[Dict[str, str]]:
    """
    List all available skills on this server.
    Use this to discover what capabilities are available.
    """
    return registry.list_skills()

@mcp.tool()
def get_skill_details(skill_name: str) -> str:
    """
    Get the detailed JSON schema for a specific skill.
    Call this when you want to use a specific skill to understand the EXACT arguments required.
    Returns a JSON string containing the tool definitions.
    """
    from .skills.introspection import generate_tool_schema
    
    skill = registry.get_skill(skill_name)
    if not skill:
        return f"Skill '{skill_name}' not found."
    
    # Generate schemas for all tools in the skill
    tools_schemas = []
    for tool in skill.get_tools():
        try:
            schema = generate_tool_schema(tool)
            tools_schemas.append(schema)
        except Exception as e:
            tools_schemas.append({"name": tool.__name__, "error": str(e)})
    
    return json.dumps({
        "skill": skill.name,
        "description": skill.description,
        "tools": tools_schemas
    }, indent=2)

@mcp.tool()
def execute_skill_tool(skill_name: str, tool_name: str, arguments: str) -> str:
    """
    Execute a specific tool within a skill.
    'arguments' should be a JSON string of arguments for the tool.
    """
    skill = registry.get_skill(skill_name)
    if not skill:
        return f"Error: Skill '{skill_name}' not found."
    
    # Find the tool function
    tool_func = None
    for tool in skill.get_tools():
        if tool.__name__ == tool_name:
            tool_func = tool
            break
            
    if not tool_func:
        return f"Error: Tool '{tool_name}' not found in skill '{skill_name}'."
        
    try:
        args_dict = json.loads(arguments)
    except json.JSONDecodeError:
        return "Error: arguments must be a valid JSON string."
        
    try:
        # Call the function with unpacked arguments
        result = tool_func(**args_dict)
        return str(result)
    except Exception as e:
        return f"Error executing tool: {str(e)}"

if __name__ == "__main__":
    # Run the server
    mcp.run()

import asyncio
import os
import sys
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agents.base import LLMConfig
from agents.orchestrator import OrchestratorAgent
from agents.workers import ClassificationAgent, ResolutionAgent

# Configuration
# Ideally these come from env vars
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

async def main():
    if not OPENAI_API_KEY:
        print("Please set OPENAI_API_KEY environment variable.")
        return

    # Define Agent Configs
    # Demonstrating different "LLMs" (simulated by same client but configurable)
    orch_config = LLMConfig(model="gpt-4o", api_key=OPENAI_API_KEY)
    class_config = LLMConfig(model="gpt-3.5-turbo", api_key=OPENAI_API_KEY)
    res_config = LLMConfig(model="gpt-4o", api_key=OPENAI_API_KEY)

    # Initialize Agents
    orchestrator = OrchestratorAgent(orch_config)
    classifier = ClassificationAgent(class_config)
    resolver = ResolutionAgent(res_config)

    # MCP Server Parameters
    # We run the server.py script as a subprocess
    server_script = os.path.join(os.path.dirname(__file__), "mcp_server", "server.py")
    server_params = StdioServerParameters(
        command="python",
        args=[server_script],
        env=os.environ.copy()
    )

    async with AsyncExitStack() as stack:
        # Connect to MCP Server
        transport = await stack.enter_async_context(stdio_client(server_params))
        session = await stack.enter_async_context(ClientSession(transport, transport))
        await session.initialize()

        print("Connected to Ticketing MCP Server.")

        # Agent Loop
        # 1. List Tickets
        result = await session.call_tool("list_tickets", arguments={})
        tickets = result.content[0].text
        # Parse JSON from tool output check (FastMCP returns text representation or valid JSON?)
        # Base implementation of FastMCP usually returns JSON-serializable structure, 
        # but the client wrapper might wrap it. 
        # mcp-python SDK tools return a list of Content (TextContent/ImageContent).
        
        # Let's assume for this demo we parse the text JSON
        import json
        try:
             tickets_data = json.loads(tickets)
        except:
             # If it's already a list/dict (unlikely from text content) or string parsing needed
             print(f"Raw ticket data: {tickets}")
             # In a real app we'd need robust parsing. 
             # For now let's hope my server returns clean JSON string or we adjust server.
             # Actually FastMCP tools return the data directly, but over stdio it's serialized.
             # session.call_tool returns CallToolResult. content is list[TextContent|ImageContent].
             # We need to parse ticket data from result.content[0].text
             try:
                tickets_data = json.loads(tickets)
             except json.JSONDecodeError:
                 print("Could not parse tickets JSON.")
                 tickets_data = []

        print(f"Found {len(tickets_data)} tickets.")

        for ticket in tickets_data:
            print(f"\n--- Processing Ticket {ticket['id']}: {ticket['title']} ---")
            
            # Orchestrator decides
            plan = orchestrator.plan(ticket)
            print(f"Orchestrator Plan: {plan}")

            if plan == "CLASSIFY":
                print("Running Classification...")
                classification = classifier.classify(ticket['title'], ticket['description'])
                print(f"Result: {classification}")
                
                # Update ticket via MCP
                await session.call_tool("update_ticket_category", arguments={
                    "ticket_id": ticket['id'],
                    "category": classification.get("category", "Other")
                })
                # We could also update priority if we added that tool
                
            elif plan == "RESOLVE":
                print("Running Resolution...")
                resolution = resolver.resolve(ticket)
                print(f"Resolution: {resolution}")
                
                # Add comment
                await session.call_tool("add_ticket_comment", arguments={
                    "ticket_id": ticket['id'],
                    "comment": resolution
                })
                
                # Close Ticket
                await session.call_tool("update_ticket_status", arguments={
                    "ticket_id": ticket['id'],
                    "status": "resolved"
                })
                print("Ticket resolved.")
            
            elif plan == "DONE":
                print("Ticket is already done.")

if __name__ == "__main__":
    asyncio.run(main())

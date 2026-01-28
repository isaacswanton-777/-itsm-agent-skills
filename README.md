# ITSM AI Agent

This project implements an autonomous AI agent system designed to handle IT Service Management (ITSM) tasks. It leverages the **Model Context Protocol (MCP)** to orchestrate multiple specialized agents for ticket management.

## Components

The system consists of three main agents:
*   **Orchestrator**: Analyzes incoming tickets and delegates tasks.
*   **Classifier**: Categorizes tickets based on content and updates metadata.
*   **Resolver**: Drafts solutions for common issues and closes tickets.

## Setup

1.  **Environment**:
    Copy `.env.example` to `.env` and add your API keys:
    ```bash
    cp .env.example .env
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run**:
    ```bash
    python src/main.py
    ```

## Architecture

The project uses a local MCP server (`src/mcp_server`) to simulate a ticketing system API. The agents (`src/agents`) interact with this server to read and modify ticket state.

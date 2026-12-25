# OpsFlo AI Developer Technical Assessment

This repository contains my implementation for the **OpsFlo AI Developer Technical Assessment**.

Per the assessment instructions, two tasks are implemented—one from **Group 1** and one from **Group 2**—as independent, modular projects inside a single repository.

## Selected Tasks

| Group | Task | Folder | Status |
| ----- | ---- | ------ | ------ |
| Group 1 | **Task 2 — MCP Server + Tool Integration** | [`task-2-mcp-tool-integration/`](task-2-mcp-tool-integration/) | Complete |
| Group 2 | **Task 5 — Structured Tool Calling & Function Execution** | [`task-5-structured-tool-calling/`](task-5-structured-tool-calling/) | Complete |

## Repository Structure

```text
opsflo-ai-developer/
├── task-2-mcp-tool-integration/       # Group 1: MCPServer (mcp 2.x) + stdio client + LLM adapter
├── task-5-structured-tool-calling/    # Group 2: Pydantic schemas + safe dispatch + logging
├── documentation/                     # Assumptions, trade-offs, production improvements, architecture
│   ├── assumptions.md
│   ├── tradeoffs.md
│   ├── production_improvements.md
│   └── architecture.md
├── .gitignore
├── requirements.txt
└── README.md
```

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Task 2 (MCP Server + Client)
python task-2-mcp-tool-integration/database/init_db.py
python task-2-mcp-tool-integration/client.py --list-tools
python task-2-mcp-tool-integration/client.py --demo --query "Show all high priority maintenance complaints."

# Task 5 (Structured Tool Calling)
python task-5-structured-tool-calling/main.py --demo --query "Calculate downtime cost for 5 hours at 2000 per hour."

# Run all unit tests
python -m unittest discover -s task-2-mcp-tool-integration/tests -v
python -m unittest discover -s task-5-structured-tool-calling/tests -v
```

To run with a live LLM, copy `.env.example` to `.env` inside either task folder and add `GEMINI_API_KEY` (defaults to `gemini-4-hydrogen`) or `OPENAI_API_KEY`.

## Documentation

- [Assumptions](documentation/assumptions.md)
- [Design Trade-offs](documentation/tradeoffs.md)
- [Production Improvements](documentation/production_improvements.md)
- [Architecture Diagrams](documentation/architecture.md)

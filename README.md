# OpsFlo AI Developer Technical Assessment

This repository contains my implementation for the **OpsFlo AI Developer Technical Assessment**.

Per the assessment instructions, two tasks are implemented—one from **Group 1** and one from **Group 2**—as independent, modular projects inside a single repository.

## Selected Tasks

| Group | Task | Folder | Status |
| ----- | ---- | ------ | ------ |
| Group 1 | **Task 2 — MCP Server + Tool Integration** | [`task-2-mcp-tool-integration/`](task-2-mcp-tool-integration/) | Implemented & tested |
| Group 2 | **Task 5 — Structured Tool Calling & Function Execution** | `task-5-structured-tool-calling/` | Planned next |

## Repository Structure

```text
opsflo-ai-developer/
├── task-2-mcp-tool-integration/    # Group 1: FastMCP server + stdio client + LLM adapter
├── documentation/                  # Assumptions, trade-offs, production improvements, architecture
│   ├── assumptions.md
│   ├── tradeoffs.md
│   ├── production_improvements.md
│   └── architecture.md
├── .gitignore
├── requirements.txt
└── README.md
```

## Quick Start (Task 2)

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (or: source .venv/bin/activate on macOS/Linux)
pip install -r task-2-mcp-tool-integration/requirements.txt
python task-2-mcp-tool-integration/database/init_db.py
python task-2-mcp-tool-integration/client.py --list-tools
python task-2-mcp-tool-integration/client.py --demo --query "Show all high priority maintenance complaints."
```

For full setup, environment configuration (`.env`), live LLM execution, and unit tests, see [`task-2-mcp-tool-integration/README.md`](task-2-mcp-tool-integration/README.md).

## Documentation

- [Assumptions](documentation/assumptions.md)
- [Design Trade-offs](documentation/tradeoffs.md)
- [Production Improvements](documentation/production_improvements.md)
- [Architecture Diagrams](documentation/architecture.md)

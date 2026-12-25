# Task 2 — MCP Server + Tool Integration

A Model Context Protocol (MCP) server and client demonstrating standardized tool discovery, secure tool execution, and LLM-driven tool calling over local `stdio` transport.

## Architecture

```text
User Query
   │
   ▼
MCP Client (client.py) + LLM Handler (llm_handler.py)
   │  1. Connects over stdio
   │  2. Discovers tools & JSON schemas (list_tools)
   │  3. Sends schemas to LLM -> selects tool + args
   │  4. Calls tool (call_tool)
   ▼
MCP Server (server.py — MCPServer)
   ├── sql_query(query)                -> Read-only SQLite (SELECT only)
   ├── read_file(file_path)            -> Sandboxed to sample_files/
   └── calculate_downtime_cost(...)    -> Finite, non-negative validation
```

## Project Structure

```text
task-2-mcp-tool-integration/
├── server.py               # FastMCP server registering all 3 tools
├── client.py               # MCP stdio client with dynamic tool discovery
├── llm_handler.py          # OpenAI-compatible & Gemini LLM adapter (+ --demo router)
├── tools/
│   ├── sql_tool.py         # Read-only SQLite validation + execution
│   ├── file_tool.py        # Path-traversal guarded file reader
│   └── calculator_tool.py  # Downtime cost calculator with validation
├── database/
│   ├── init_db.py          # Idempotent SQLite seed script
│   └── sample.db           # Equipment & maintenance complaints database
├── sample_files/
│   ├── maintenance.txt     # Maintenance inspection manual
│   └── safety_checklist.txt# Pre-shift safety checklist
├── sample_inputs/
│   └── sample_queries.json # Normal + edge-case prompts
├── sample_outputs/
│   └── demo_outputs.json   # Captured real MCP execution outputs
├── logs/
│   └── mcp_execution_logs.json
├── tests/
│   └── test_tools.py       # Unit tests for tools and security checks
├── .env.example
├── requirements.txt
└── README.md
```

## Security Controls

- **SQL Tool (`tools/sql_tool.py`):**
  - Opens SQLite using read-only URI (`?mode=ro`).
  - Rejects non-`SELECT` statements, stacked queries (`;`), SQL comments (`--`, `/*`), and DDL/DML keywords.
  - Allows only `equipment` and `maintenance_complaints` tables.
  - Caps returned rows (`max_rows=100`).
- **File Tool (`tools/file_tool.py`):**
  - Resolves paths relative to `sample_files/` and enforces `is_relative_to(base_dir)` to block `../` traversal and absolute paths.
  - Restricts extensions to `.txt`, `.md`, `.csv`, `.json` and caps size at 100 KB.
- **Calculator Tool (`tools/calculator_tool.py`):**
  - Rejects booleans, non-numeric values, `NaN`/`inf`, and negative numbers.

## Setup

From the repository root:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r task-2-mcp-tool-integration/requirements.txt
python task-2-mcp-tool-integration/database/init_db.py
```

Copy `.env.example` to `.env` inside `task-2-mcp-tool-integration/` and set either:
- `OPENAI_API_KEY` (supports OpenAI, Groq, OpenRouter, Ollama via `OPENAI_BASE_URL` and `OPENAI_MODEL`), **or**
- `GEMINI_API_KEY` (uses Google's OpenAI-compatible Gemini endpoint).

## Usage

### 1. Discover Tools Exposed by the MCP Server
```bash
python task-2-mcp-tool-integration/client.py --list-tools
```

### 2. Run a Query with a Live LLM
```bash
python task-2-mcp-tool-integration/client.py --query "Show all high priority maintenance complaints."
python task-2-mcp-tool-integration/client.py --query "Read maintenance.txt and summarize inspection procedures."
python task-2-mcp-tool-integration/client.py --query "Calculate downtime cost for 5 hours at 2000 per hour."
```

### 3. Run Offline Demo Mode (No API Key Required)
Uses a deterministic router so reviewers can verify the real MCP `stdio` client-server protocol, tool discovery, execution, and security blocks without API credentials:
```bash
python task-2-mcp-tool-integration/client.py --demo --query "Calculate downtime cost for 5 hours at 2000 per hour."
```

### 4. Interactive Mode
```bash
python task-2-mcp-tool-integration/client.py
```

### 5. Run Unit Tests
```bash
python -m unittest discover -s task-2-mcp-tool-integration/tests -v
```

## Sample Inputs & Outputs

- Inputs: [`sample_inputs/sample_queries.json`](sample_inputs/sample_queries.json)
- Real captured outputs (normal + security edge cases): [`sample_outputs/demo_outputs.json`](sample_outputs/demo_outputs.json)
- Runtime logs: `logs/mcp_execution_logs.json`

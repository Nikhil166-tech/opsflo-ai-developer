# Architecture

## Task 2 — MCP Server + Tool Integration

```mermaid
flowchart LR
    U[User Query] --> C[MCP Client<br/>client.py]
    C <-->|stdio JSON-RPC| S[MCP Server<br/>MCPServer - server.py]
    C <-->|Tool schemas &<br/>decisions| L[LLM Handler<br/>llm_handler.py]
    S --> T1[sql_query<br/>Read-only SQLite]
    S --> T2[read_file<br/>Sandboxed sample_files/]
    S --> T3[calculate_downtime_cost<br/>Validated math]
    T1 --> DB[(sample.db)]
    T2 --> FS[(sample_files/)]
    C --> LOG[(logs/mcp_execution_logs.json)]
```

### Runtime Flow

1. **Startup & Discovery:** `client.py` spawns `server.py` over `stdio`, initializes an MCP `ClientSession`, and calls `session.list_tools()` to retrieve tool names, descriptions, and JSON input schemas dynamically.
2. **Tool Selection:** `llm_handler.py` converts those MCP schemas into OpenAI-compatible function definitions and sends them with the user prompt to the configured LLM (`OPENAI_API_KEY` or `GEMINI_API_KEY`).
3. **Validated Execution:** The client forwards the LLM's requested tool call to `session.call_tool()`. Each server tool independently enforces its own security and input constraints (`SELECT`-only SQL, directory sandboxing, finite non-negative numbers).
4. **Response & Logging:** The server returns structured JSON over `stdio`; the LLM synthesizes a grounded final response; and the full trace (query, discovered tools, arguments, tool output, final response) is appended to `logs/mcp_execution_logs.json`.

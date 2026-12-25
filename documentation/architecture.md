# Architecture

## Task 2 — MCP Server + Tool Integration

```mermaid
flowchart LR
    U[User Query] --> C[MCP Client<br/>client.py]
    C <-->|stdio JSON-RPC| S[MCP Server<br/>MCPServer - server.py]
    C <-->|Schemas & tool calls| L[LLM Handler<br/>llm_handler.py]
    S --> T1[sql_query<br/>Read-only SQLite]
    S --> T2[read_file<br/>Sandboxed sample_files/]
    S --> T3[calculate_downtime_cost<br/>Validated math]
    T1 --> DB[(sample.db)]
    T2 --> FS[(sample_files/)]
    C --> LOG[(logs/mcp_execution_logs.json)]
```

### Runtime Flow

1. `client.py` starts `server.py` over `stdio`, opens a `ClientSession`, and discovers tool names, descriptions, and JSON schemas via `list_tools()`.
2. `llm_handler.py` converts those schemas to OpenAI-compatible tool definitions and sends them with the query to Gemini (`gemini-4-hydrogen`) or an OpenAI-compatible model.
3. Requested tool calls execute through `session.call_tool()` where each tool independently enforces its security rules.
4. Results return to the LLM for a grounded response, and the full trace is appended to `logs/mcp_execution_logs.json`.

---

## Task 5 — Structured Tool Calling & Function Execution

```mermaid
flowchart LR
    U[User Query] --> M[CLI Entry<br/>main.py]
    M <-->|Pydantic JSON schemas<br/>& tool decisions| L[ToolCallingLLM<br/>llm_handler.py]
    M --> E[Executor<br/>executor.py]
    E -->|Validate args| P[Pydantic Schemas<br/>schemas.py]
    E -->|Dispatch map| F[Python Functions<br/>functions.py]
    M --> LOG[(logs/execution_logs.json)]
```

### Runtime Flow

1. `llm_handler.py` builds tool schemas directly from `schemas.py` (`model_json_schema()`) so LLM declarations stay in sync with runtime checks.
2. The LLM decides either `no_tool_call` (for unrelated questions) or emits a structured tool call with JSON arguments.
3. `executor.py` verifies the tool exists in `AVAILABLE_TOOLS`, validates arguments with strict Pydantic rules (`extra="forbid"`, `ge=0`, no bool/string coercion), and runs the matching Python function without `eval()`.
4. `main.py` feeds the structured result back for a final answer, and `logger.py` records the decision, arguments, status/errors, and final response with secret redaction.

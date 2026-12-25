# Design Trade-offs

## Task 2 — MCP Server + Tool Integration

| Decision | Alternative Considered | Rationale |
| -------- | ---------------------- | --------- |
| `MCPServer` (`mcp` 2.x) over local `stdio` | Streamable HTTP / SSE server | Zero network/port configuration for reviewers; uses the current official Python MCP SDK. |
| SQLite read-only URI (`?mode=ro`) + regex validation | PostgreSQL with read-only role | Self-contained, zero external dependencies, while keeping defense-in-depth. |
| Relative path resolution + `is_relative_to()` check | Fixed file ID allowlist | Lets new docs be added to `sample_files/` without code changes while blocking traversal and absolute paths. |
| Single `openai` SDK adapter (with Gemini OpenAI-compat URL) | Separate SDKs per LLM provider | Keeps `requirements.txt` lean while supporting Gemini (`gemini-4-hydrogen`), OpenAI, Groq, and Ollama. |
| Explicit `--demo` offline router | Mocking out the MCP server | The real MCP server, `stdio` transport, JSON schemas, and tool validators still run end-to-end. |

## Task 5 — Structured Tool Calling & Function Execution

| Decision | Alternative Considered | Rationale |
| -------- | ---------------------- | --------- |
| Schemas generated from Pydantic (`model_json_schema()`) | Hand-written JSON schemas | Single source of truth—tool definitions sent to the LLM never drift from runtime validation. |
| Explicit `extra="forbid"` + custom numeric validator | Default Pydantic coercion | Rejects hallucinated fields, booleans, and numeric strings that default Pydantic would silently accept. |
| Dictionary dispatch (`AVAILABLE_TOOLS`) | `eval()` or `getattr()` | Prevents arbitrary code execution and makes unknown-tool handling explicit. |
| Sentence-based `generate_summary` | Nested LLM summarization call | Deterministic, zero extra latency/cost, and easy to unit test. |
| JSON array log file (`logs/execution_logs.json`) | Rotating log files / external SIEM | Human-readable for reviewers checking assessment deliverables directly on GitHub. |

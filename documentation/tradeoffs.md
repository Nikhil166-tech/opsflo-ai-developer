# Design Trade-offs

## Task 2 — MCP Server + Tool Integration

| Decision | Alternative Considered | Rationale |
| -------- | ---------------------- | --------- |
| `MCPServer` (mcp 2.x) over local `stdio` | Streamable HTTP / SSE server | Zero network/port configuration for reviewers; follows the official Python MCP SDK standard. |
| SQLite read-only URI (`?mode=ro`) + regex validation | PostgreSQL with DB-level read-only role | Self-contained, zero external dependencies, while still demonstrating defense-in-depth (connection mode + query validator). |
| Relative path resolution + `is_relative_to()` check | File ID allowlist dictionary | Allows adding new maintenance docs to `sample_files/` without code changes while still blocking path traversal (`../`) and absolute paths. |
| Single `openai` SDK adapter (with Gemini OpenAI-compat URL) | Separate SDKs per LLM provider | Keeps `requirements.txt` lean while still letting reviewers plug in OpenAI, Gemini, Groq, or Ollama. |
| Explicit `--demo` offline router | Mocking out the MCP server in tests | The MCP server, `stdio` transport, JSON schemas, and tool validators still run for real—only the LLM decision step is replaced when `--demo` is passed. |

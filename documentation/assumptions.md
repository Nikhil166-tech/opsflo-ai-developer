# Assumptions

## Task 2 — MCP Server + Tool Integration

1. **Local Database Scope:** The SQL tool queries a local SQLite database (`database/sample.db`) containing two tables: `equipment` and `maintenance_complaints`.
2. **Read-Only Access:** Because an LLM constructs or triggers queries, database access is strictly read-only (`SELECT` only on allowed tables). No writes or schema modifications are exposed.
3. **Approved File Directory:** Only text-like files inside `task-2-mcp-tool-integration/sample_files/` (`.txt`, `.md`, `.csv`, `.json`) under 100 KB are readable.
4. **Currency Default:** The downtime calculator defaults to `INR` when the user does not specify a currency.
5. **Local Transport:** Communication between the MCP client and server uses local `stdio` transport, which is well suited for single-machine evaluation without deploying a separate HTTP server.
6. **LLM Provider Flexibility:** The client supports any OpenAI-compatible API endpoint (OpenAI, Groq, OpenRouter, Ollama) as well as Google Gemini via `GEMINI_API_KEY`. An explicit `--demo` flag is included solely to verify the MCP client-server loop offline without API keys.

# Assumptions

## Task 2 — MCP Server + Tool Integration

1. **Local Database Scope:** The SQL tool queries a local SQLite database (`database/sample.db`) containing `equipment` and `maintenance_complaints`, seeded with synthetic demo records by `database/init_db.py`.
2. **Read-Only Access:** Database access is strictly read-only (`SELECT` only on allowed tables). No writes or schema changes are exposed.
3. **Approved File Directory:** Only text-like files inside `task-2-mcp-tool-integration/sample_files/` (`.txt`, `.md`, `.csv`, `.json`) under 100 KB can be read.
4. **Currency Default:** The downtime calculator defaults to `INR` when no currency is specified.
5. **Local Transport:** Communication between client and server uses local `stdio` transport.
6. **LLM Provider Flexibility:** Supports Google Gemini (`gemini-4-hydrogen` default) and OpenAI-compatible APIs. An explicit `--demo` flag lets reviewers test the MCP protocol offline without API keys.

## Task 5 — Structured Tool Calling & Function Execution

1. **Role Separation:** The LLM decides which function to call and proposes JSON arguments; Python functions perform the actual math and text processing.
2. **Strict Validation:** All tool arguments must pass Pydantic validation (`extra="forbid"`, `ge=0`, no boolean-to-number coercion, finite values only) before execution.
3. **Safe Dispatch:** Execution happens exclusively through an explicit `AVAILABLE_TOOLS` dictionary—never `eval()` or dynamic imports.
4. **Deterministic Summarization:** `generate_summary` uses sentence-extraction so its behavior is predictable, testable offline, and avoids nested LLM calls.
5. **Log Hygiene:** Runtime logs record decisions, arguments, validation errors, and final responses with secret-like keys automatically redacted.

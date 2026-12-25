# Production Improvements

## Task 2 — MCP Server + Tool Integration

1. **Database & SQL Parsing:** Move to PostgreSQL with a dedicated read-only role and replace regex SQL checks with a full SQL AST parser (e.g., `sqlglot`) to safely support CTEs and complex joins.
2. **Remote Transport & Auth:** Upgrade from local `stdio` to Streamable HTTP over TLS with OAuth 2.0 / bearer tokens and per-user RBAC.
3. **Observability & Limits:** Add OpenTelemetry tracing, query timeouts, concurrency caps, and centralized audit logging.
4. **Object Storage:** Back the file tool with S3/GCS and versioned document metadata instead of a local folder.

## Task 5 — Structured Tool Calling & Function Execution

1. **Retry & Self-Correction Loop:** Feed Pydantic `ValidationError` details back to the LLM (bounded retries) so it can fix malformed arguments or ask the user for missing fields naturally.
2. **Idempotency & Permissions:** Add per-tool authorization scopes, rate limits, and idempotency keys before adding state-changing tools.
3. **Structured Logging Backend:** Replace the local JSON file with append-only JSONL or a database/log pipeline to avoid race conditions under concurrent requests.
4. **Eval Suite:** Run automated regression evaluations measuring tool-selection accuracy, argument fidelity, and refusal rate on unrelated or adversarial prompts.
5. **Abstractive Summarization:** Optionally swap or augment `generate_summary` with a grounded LLM call for long multi-page maintenance logs.

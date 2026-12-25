# Production Improvements

## Task 2 — MCP Server + Tool Integration

1. **Database & Query Parsing:** Replace SQLite with PostgreSQL under a dedicated read-only database role, and swap regex validation for a full SQL AST parser (e.g., `sqlglot`) to safely handle subqueries, CTEs, and aliases.
2. **Remote Transport & Auth:** Move from local `stdio` to Streamable HTTP / TLS with OAuth 2.0 / bearer tokens and per-user role-based access control (RBAC) for tools.
3. **Observability & Auditing:** Emit structured JSON logs to a centralized collector (OpenTelemetry / Datadog) capturing latency, tool error rates, token usage, and user identity—with PII/secret redaction.
4. **Rate Limiting & Timeouts:** Enforce per-client query timeouts, max concurrency, and SQL statement execution timeouts to prevent expensive full-table scans.
5. **Expanded Knowledge Sources:** Back the file tool with object storage (S3/GCS) and versioned document metadata instead of a local folder.
6. **Automated Evaluation:** Add end-to-end eval suites testing LLM tool-selection accuracy and prompt-injection resistance across adversarial inputs.

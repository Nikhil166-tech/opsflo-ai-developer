"""Read-only SQL query tool for the Task 2 MCP server."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "database" / "sample.db"
ALLOWED_TABLES = frozenset({"equipment", "maintenance_complaints"})
FORBIDDEN_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX)\b",
    re.IGNORECASE,
)
COMMENT_PATTERN = re.compile(r"(--|/\*|\*/)")
TABLE_REF_PATTERN = re.compile(r"\b(?:FROM|JOIN)\s+([`\"']?)([a-zA-Z_][a-zA-Z0-9_]*)\1", re.IGNORECASE)
DEFAULT_ROW_LIMIT = 100


def validate_select_query(query: str) -> str:
    """Validate that a query is a single read-only SELECT referencing allowed tables."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query must be a non-empty string.")

    cleaned = query.strip()
    # Strip a single trailing semicolon so benign queries like "SELECT ...;" pass.
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()

    if ";" in cleaned:
        raise ValueError("Only a single SQL statement is permitted.")

    if COMMENT_PATTERN.search(cleaned):
        raise ValueError("SQL comments are not permitted.")

    if not re.match(r"^SELECT\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT queries are permitted.")

    if FORBIDDEN_KEYWORDS.search(cleaned):
        raise ValueError("Query contains forbidden write or administrative SQL keywords.")

    referenced_tables = {match.group(2).lower() for match in TABLE_REF_PATTERN.finditer(cleaned)}
    if not referenced_tables:
        raise ValueError("Query must reference an allowed table (equipment or maintenance_complaints).")

    disallowed = referenced_tables - ALLOWED_TABLES
    if disallowed:
        allowed_list = ", ".join(sorted(ALLOWED_TABLES))
        bad_list = ", ".join(sorted(disallowed))
        raise ValueError(f"Access denied for table(s): {bad_list}. Allowed tables: {allowed_list}.")

    return cleaned


def run_read_only_query(query: str, db_path: Path = DEFAULT_DB_PATH, max_rows: int = DEFAULT_ROW_LIMIT) -> dict[str, Any]:
    """Execute a validated read-only SELECT query against the SQLite database."""
    safe_query = validate_select_query(query)

    if not db_path.exists():
        raise FileNotFoundError(f"Database file not found at {db_path}. Run database/init_db.py first.")

    if max_rows <= 0:
        raise ValueError("max_rows must be a positive integer.")

    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(safe_query)
        rows = cursor.fetchmany(max_rows)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        records = [dict(row) for row in rows]

    return {
        "query": safe_query,
        "columns": columns,
        "row_count": len(records),
        "rows": records,
    }

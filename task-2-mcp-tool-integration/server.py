"""MCP server exposing read-only SQL, sandboxed file, and calculator tools."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

# Ensure local modules resolve cleanly when launched via stdio from any working directory.
PROJECT_DIR = Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from database.init_db import init_database  # noqa: E402
from tools.calculator_tool import calculate_downtime  # noqa: E402
from tools.file_tool import list_approved_files, read_approved_file  # noqa: E402
from tools.sql_tool import run_read_only_query  # noqa: E402

mcp = MCPServer("OpsFlo Tools")


def _format_response(payload: dict[str, Any]) -> str:
    return json.dumps(payload, indent=2, ensure_ascii=False)


def _format_error(tool_name: str, error: Exception) -> str:
    return _format_response(
        {
            "ok": False,
            "tool": tool_name,
            "error": type(error).__name__,
            "message": str(error),
        }
    )


@mcp.tool()
def sql_query(query: str) -> str:
    """Execute a read-only SELECT query on the OpsFlo maintenance SQLite database.

    Allowed tables and columns:
    - equipment(equipment_id, name, department, status, last_serviced)
    - maintenance_complaints(id, equipment_id, complaint, category, priority, status, estimated_downtime_hours, created_at)

    Write operations (INSERT, UPDATE, DELETE, DROP, etc.) and SQL comments are blocked.
    """
    try:
        result = run_read_only_query(query)
        return _format_response({"ok": True, "tool": "sql_query", "result": result})
    except (ValueError, FileNotFoundError) as exc:
        return _format_error("sql_query", exc)
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        return _format_error("sql_query", exc)


@mcp.tool()
def read_file(file_path: str) -> str:
    """Read an approved maintenance document from the local sample_files/ directory.

    Pass a relative file name such as 'maintenance.txt' or 'safety_checklist.txt'.
    Absolute paths, path traversal (../), and non-text files are blocked.
    """
    try:
        result = read_approved_file(file_path)
        return _format_response({"ok": True, "tool": "read_file", "result": result})
    except (ValueError, FileNotFoundError) as exc:
        return _format_error("read_file", exc)
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        return _format_error("read_file", exc)


@mcp.tool()
def calculate_downtime_cost(hours: float, cost_per_hour: float, currency: str = "INR") -> str:
    """Calculate total equipment downtime cost given downtime hours and hourly cost.

    Rejects negative, boolean, or non-finite numeric values.
    """
    try:
        result = calculate_downtime(hours=hours, cost_per_hour=cost_per_hour, currency=currency)
        return _format_response({"ok": True, "tool": "calculate_downtime_cost", "result": result})
    except ValueError as exc:
        return _format_error("calculate_downtime_cost", exc)
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        return _format_error("calculate_downtime_cost", exc)


if __name__ == "__main__":
    # Guarantee the sample database exists before accepting client tool calls.
    init_database()
    # Expose available files in stderr only (stdout is reserved for MCP JSON-RPC frames).
    available = ", ".join(list_approved_files())
    print(f"[OpsFlo MCP Server] Ready. Approved files: {available}", file=sys.stderr)
    mcp.run(transport="stdio")

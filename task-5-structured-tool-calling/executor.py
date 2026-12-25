from typing import Any

from pydantic import ValidationError

from functions import AVAILABLE_TOOLS
from schemas import TOOL_SCHEMAS


def execute_tool(tool_name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    """Validate arguments against the tool's Pydantic schema and run it safely."""
    if tool_name not in AVAILABLE_TOOLS or tool_name not in TOOL_SCHEMAS:
        return {
            "tool_name": tool_name,
            "status": "error",
            "error_type": "UnknownTool",
            "message": f"Tool '{tool_name}' is not registered.",
            "result": None,
        }

    if not isinstance(arguments, dict):
        return {
            "tool_name": tool_name,
            "status": "error",
            "error_type": "InvalidArgumentsType",
            "message": "Tool arguments must be a JSON object.",
            "result": None,
        }

    schema_cls = TOOL_SCHEMAS[tool_name]
    try:
        validated = schema_cls(**arguments)
    except ValidationError as exc:
        errors = [
            {
                "field": ".".join(str(p) for p in err["loc"]),
                "message": err["msg"],
            }
            for err in exc.errors()
        ]
        return {
            "tool_name": tool_name,
            "status": "validation_error",
            "error_type": "ValidationError",
            "errors": errors,
            "result": None,
        }

    func = AVAILABLE_TOOLS[tool_name]
    result = func(**validated.model_dump())
    return {
        "tool_name": tool_name,
        "status": "success",
        "arguments": validated.model_dump(),
        "result": result,
    }

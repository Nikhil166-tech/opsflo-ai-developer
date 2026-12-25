"""Validated calculator tool for the Task 2 MCP server."""

from __future__ import annotations

import math
from typing import Any


def _validate_non_negative_number(value: float, name: str) -> float:
    """Ensure an input is a finite, non-negative number (booleans rejected)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a numeric value.")

    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{name} must be a finite number.")

    if numeric < 0:
        raise ValueError(f"{name} cannot be negative (received {numeric}).")

    return numeric


def calculate_downtime(hours: float, cost_per_hour: float, currency: str = "INR") -> dict[str, Any]:
    """Calculate total equipment downtime cost with strict input validation."""
    safe_hours = _validate_non_negative_number(hours, "hours")
    safe_rate = _validate_non_negative_number(cost_per_hour, "cost_per_hour")

    if not isinstance(currency, str) or not currency.strip():
        raise ValueError("currency must be a non-empty string.")

    code = currency.strip().upper()
    total_cost = round(safe_hours * safe_rate, 2)

    return {
        "hours": safe_hours,
        "cost_per_hour": safe_rate,
        "currency": code,
        "total_cost": total_cost,
        "formula": f"{safe_hours} * {safe_rate} = {total_cost} {code}",
    }

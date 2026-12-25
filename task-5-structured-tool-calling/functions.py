import re
from typing import Any


def calculate_downtime(hours: float, cost_per_hour: float, currency: str = "INR") -> dict[str, Any]:
    code = currency.strip().upper()
    total = round(hours * cost_per_hour, 2)
    return {
        "hours": hours,
        "cost_per_hour": cost_per_hour,
        "currency": code,
        "total_cost": total,
    }


def estimate_repair_cost(parts_cost: float, labor_cost: float, currency: str = "INR") -> dict[str, Any]:
    code = currency.strip().upper()
    total = round(parts_cost + labor_cost, 2)
    return {
        "parts_cost": parts_cost,
        "labor_cost": labor_cost,
        "currency": code,
        "total_repair_cost": total,
    }


def generate_summary(report_text: str, max_sentences: int = 2) -> dict[str, Any]:
    cleaned = re.sub(r"\s+", " ", report_text).strip()
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", cleaned) if s.strip()]
    if not sentences:
        sentences = [cleaned]

    selected = sentences[:max_sentences]
    summary = " ".join(selected)
    return {
        "summary": summary,
        "original_word_count": len(cleaned.split()),
        "summary_word_count": len(summary.split()),
        "sentences_used": len(selected),
    }


AVAILABLE_TOOLS = {
    "calculate_downtime": calculate_downtime,
    "estimate_repair_cost": estimate_repair_cost,
    "generate_summary": generate_summary,
}

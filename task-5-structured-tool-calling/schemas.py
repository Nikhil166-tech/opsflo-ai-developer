import math
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _check_finite_number(value: Any) -> Any:
    # Pydantic coerces bools and numeric strings by default; block those explicitly.
    if isinstance(value, bool):
        raise ValueError("Boolean values are not valid numeric inputs.")
    if not isinstance(value, (int, float)):
        raise ValueError("Value must be a number.")
    if not math.isfinite(float(value)):
        raise ValueError("Value must be finite.")
    return value


class DowntimeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hours: float = Field(..., ge=0, description="Total downtime duration in hours.")
    cost_per_hour: float = Field(..., ge=0, description="Operational cost per hour of downtime.")
    currency: str = Field(default="INR", min_length=1, max_length=10, description="Currency code.")

    @field_validator("hours", "cost_per_hour", mode="before")
    @classmethod
    def validate_numeric(cls, value: Any) -> Any:
        return _check_finite_number(value)


class RepairCostInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parts_cost: float = Field(..., ge=0, description="Cost of replacement parts.")
    labor_cost: float = Field(..., ge=0, description="Total labor cost for the repair.")
    currency: str = Field(default="INR", min_length=1, max_length=10, description="Currency code.")

    @field_validator("parts_cost", "labor_cost", mode="before")
    @classmethod
    def validate_numeric(cls, value: Any) -> Any:
        return _check_finite_number(value)


class SummaryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    report_text: str = Field(..., min_length=10, description="Raw maintenance report text to summarize.")
    max_sentences: int = Field(default=2, ge=1, le=5, description="Maximum number of sentences in the summary.")

    @field_validator("report_text")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise ValueError("report_text must contain at least 10 non-whitespace characters.")
        return cleaned

    @field_validator("max_sentences", mode="before")
    @classmethod
    def validate_int(cls, value: Any) -> Any:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("max_sentences must be an integer.")
        return value


TOOL_SCHEMAS: dict[str, type[BaseModel]] = {
    "calculate_downtime": DowntimeInput,
    "estimate_repair_cost": RepairCostInput,
    "generate_summary": SummaryInput,
}

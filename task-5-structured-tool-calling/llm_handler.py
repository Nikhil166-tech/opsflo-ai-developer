import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from schemas import TOOL_SCHEMAS

load_dotenv(Path(__file__).resolve().parent / ".env")

SYSTEM_PROMPT = (
    "You are an OpsFlo maintenance assistant with structured tool-calling access. "
    "Call a tool only when the user's request matches it. "
    "Do not call unrelated tools for general questions. "
    "Never guess missing required values—ask for them or let schema validation report the error."
)

TOOL_DESCRIPTIONS = {
    "calculate_downtime": "Calculate total equipment downtime cost from hours and hourly cost.",
    "estimate_repair_cost": "Calculate total repair expense from parts cost and labor cost.",
    "generate_summary": "Summarize an industrial maintenance report into concise sentences.",
}


def build_tool_definitions() -> list[dict[str, Any]]:
    definitions: list[dict[str, Any]] = []
    for name, schema_cls in TOOL_SCHEMAS.items():
        json_schema = schema_cls.model_json_schema()
        json_schema.pop("title", None)
        definitions.append(
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": TOOL_DESCRIPTIONS[name],
                    "parameters": json_schema,
                },
            }
        )
    return definitions


@dataclass
class ModelTurn:
    content: str | None
    tool_calls: list[dict[str, Any]]
    provider: str
    raw_message: dict[str, Any] | None = None


class ToolCallingLLM:
    """Supports Google Gemini (gemini-4-hydrogen) and OpenAI-compatible APIs."""

    def __init__(self, demo_mode: bool = False) -> None:
        self.demo_mode = demo_mode
        self.client: OpenAI | None = None
        self.model = ""
        self.provider = "demo"
        if not demo_mode:
            self._init_client()

    def _init_client(self) -> None:
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
        openai_key = os.getenv("OPENAI_API_KEY", "").strip()

        if gemini_key and not gemini_key.startswith("your_"):
            self.model = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip()
            self.client = OpenAI(
                api_key=gemini_key,
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            )
            self.provider = "gemini"
            return

        if openai_key and not openai_key.startswith("your_"):
            base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
            self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
            self.client = OpenAI(api_key=openai_key, base_url=base_url)
            self.provider = "openai-compatible"
            return

        raise RuntimeError(
            "No API key found. Set GEMINI_API_KEY or OPENAI_API_KEY in "
            "task-5-structured-tool-calling/.env, or run with --demo."
        )

    def decide(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> ModelTurn:
        if self.demo_mode:
            return self._demo_decide(messages)

        assert self.client is not None
        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
        }
        if self.provider != "gemini":
            kwargs["temperature"] = 0

        resp = self.client.chat.completions.create(**kwargs)
        msg = resp.choices[0].message
        calls: list[dict[str, Any]] = []
        if msg.tool_calls:
            for call in msg.tool_calls:
                try:
                    args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = None
                calls.append({"id": call.id, "name": call.function.name, "arguments": args})

        return ModelTurn(
            content=msg.content,
            tool_calls=calls,
            provider=self.provider,
            raw_message=msg.model_dump(exclude_none=True),
        )

    def _demo_decide(self, messages: list[dict[str, Any]]) -> ModelTurn:
        last = messages[-1]
        if last.get("role") == "tool":
            return ModelTurn(
                content=f"[Demo Mode] Final structured result: {last.get('content', '')}",
                tool_calls=[],
                provider="demo",
            )

        text = str(last.get("content", ""))
        lower = text.lower()
        nums = [float(n.replace(",", "")) for n in re.findall(r"-?\d+(?:,\d+)*(?:\.\d+)?", text)]

        if "downtime" in lower and ("hour" in lower or "cost" in lower):
            if len(nums) >= 2:
                return ModelTurn(
                    content=None,
                    tool_calls=[
                        {
                            "id": "demo_downtime_1",
                            "name": "calculate_downtime",
                            "arguments": {"hours": nums[0], "cost_per_hour": nums[1]},
                        }
                    ],
                    provider="demo",
                )
            if len(nums) == 1:
                return ModelTurn(
                    content=None,
                    tool_calls=[
                        {
                            "id": "demo_downtime_missing",
                            "name": "calculate_downtime",
                            "arguments": {"hours": nums[0]},
                        }
                    ],
                    provider="demo",
                )

        if "repair" in lower and ("part" in lower or "labo" in lower):
            if len(nums) >= 2:
                return ModelTurn(
                    content=None,
                    tool_calls=[
                        {
                            "id": "demo_repair_1",
                            "name": "estimate_repair_cost",
                            "arguments": {"parts_cost": nums[0], "labor_cost": nums[1]},
                        }
                    ],
                    provider="demo",
                )

        if "summarize" in lower or "summary" in lower:
            report = text.split(":", 1)[1].strip() if ":" in text else text
            return ModelTurn(
                content=None,
                tool_calls=[
                    {
                        "id": "demo_summary_1",
                        "name": "generate_summary",
                        "arguments": {"report_text": report},
                    }
                ],
                provider="demo",
            )

        return ModelTurn(
            content="[Demo Mode] No tool needed for this query. I can calculate downtime, estimate repair costs, or summarize maintenance reports.",
            tool_calls=[],
            provider="demo",
        )

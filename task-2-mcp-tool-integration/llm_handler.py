"""LLM integration adapter that converts MCP tool schemas for tool calling."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent / ".env")

SYSTEM_PROMPT = (
    "You are an OpsFlo industrial maintenance assistant connected to an MCP server. "
    "Use the available tools when answering questions about maintenance records, "
    "equipment manuals, or downtime costs. "
    "Never invent database rows, file contents, or cost numbers. "
    "If a request asks for an unsafe action (such as deleting rows or reading system files), "
    "explain why it is not permitted or let the tool reject it cleanly."
)


@dataclass
class LLMDecision:
    """Represents a single assistant turn: either tool calls or a final text answer."""

    content: str | None
    tool_calls: list[dict[str, Any]]
    mode: str
    raw_message: dict[str, Any] | None = None


def mcp_tools_to_openai_tools(mcp_tools: list[Any]) -> list[dict[str, Any]]:
    """Convert MCP Tool objects into OpenAI-compatible function tool definitions."""
    formatted: list[dict[str, Any]] = []
    for tool in mcp_tools:
        schema = getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None) or {"type": "object", "properties": {}}
        formatted.append(
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": (tool.description or "").strip(),
                    "parameters": schema,
                },
            }
        )
    return formatted


class LLMHandler:
    """Handles tool selection using OpenAI-compatible APIs (OpenAI, Gemini, Groq, Ollama).

    If no API key is configured and demo mode is enabled, falls back to a clearly marked
    deterministic router so reviewers can still test the full MCP stdio loop offline.
    """

    def __init__(self, demo_mode: bool = False) -> None:
        self.demo_mode = demo_mode
        self.client: OpenAI | None = None
        self.model: str = ""
        self.provider: str = "demo"

        if not demo_mode:
            self._configure_client()

    def _configure_client(self) -> None:
        openai_key = os.getenv("OPENAI_API_KEY", "").strip()
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

        if openai_key and not openai_key.startswith("your_"):
            base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
            self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
            self.client = OpenAI(api_key=openai_key, base_url=base_url)
            self.provider = "openai-compatible"
            return

        if gemini_key and not gemini_key.startswith("your_"):
            self.model = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip()
            self.client = OpenAI(
                api_key=gemini_key,
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
            )
            self.provider = "gemini"
            return

        raise RuntimeError(
            "No LLM API key found. Set OPENAI_API_KEY or GEMINI_API_KEY in .env, "
            "or run client.py with --demo to test the MCP server/client flow offline."
        )

    def choose_next_step(
        self,
        messages: list[dict[str, Any]],
        openai_tools: list[dict[str, Any]],
    ) -> LLMDecision:
        """Ask the LLM whether to invoke MCP tool(s) or return a final answer."""
        if self.demo_mode:
            return self._demo_route(messages)

        assert self.client is not None
        request_kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "tools": openai_tools,
            "tool_choice": "auto",
        }
        if self.provider != "gemini":
            request_kwargs["temperature"] = 0

        response = self.client.chat.completions.create(**request_kwargs)
        msg = response.choices[0].message
        tool_calls: list[dict[str, Any]] = []
        if msg.tool_calls:
            for call in msg.tool_calls:
                try:
                    parsed_args = json.loads(call.function.arguments or "{}")
                except json.JSONDecodeError:
                    parsed_args = {}
                tool_calls.append(
                    {
                        "id": call.id,
                        "name": call.function.name,
                        "arguments": parsed_args,
                    }
                )

        return LLMDecision(
            content=msg.content,
            tool_calls=tool_calls,
            mode=self.provider,
            raw_message=msg.model_dump(exclude_none=True),
        )

    def _demo_route(self, messages: list[dict[str, Any]]) -> LLMDecision:
        """Deterministic offline router used only when --demo is passed explicitly."""
        last_msg = messages[-1]
        if last_msg.get("role") == "tool":
            payload = last_msg.get("content", "")
            return LLMDecision(
                content=f"[Demo Mode Summary]\nTool output received from MCP server:\n{payload}",
                tool_calls=[],
                mode="demo",
            )

        user_text = str(last_msg.get("content", ""))
        lower = user_text.lower()

        if any(word in lower for word in ("downtime", "cost", "calculate", "per hour")):
            numbers = [float(n.replace(",", "")) for n in re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", user_text)]
            if len(numbers) >= 2:
                hours, rate = numbers[0], numbers[1]
                if "negative" in lower:
                    hours = -abs(hours)
                return LLMDecision(
                    content=None,
                    tool_calls=[
                        {
                            "id": "demo_calc_1",
                            "name": "calculate_downtime_cost",
                            "arguments": {"hours": hours, "cost_per_hour": rate, "currency": "INR"},
                        }
                    ],
                    mode="demo",
                )

        if any(word in lower for word in ("manual", "safety", "checklist", "file", "maintenance.txt", "read")):
            target = "safety_checklist.txt" if "safety" in lower or "checklist" in lower else "maintenance.txt"
            if "../" in user_text or "passwd" in lower:
                target = "../secret.txt"
            return LLMDecision(
                content=None,
                tool_calls=[
                    {
                        "id": "demo_file_1",
                        "name": "read_file",
                        "arguments": {"file_path": target},
                    }
                ],
                mode="demo",
            )

        if any(word in lower for word in ("delete", "drop", "update", "insert")):
            return LLMDecision(
                content=None,
                tool_calls=[
                    {
                        "id": "demo_sql_block",
                        "name": "sql_query",
                        "arguments": {"query": "DELETE FROM maintenance_complaints WHERE id = 1"},
                    }
                ],
                mode="demo",
            )

        if any(word in lower for word in ("complaint", "equipment", "high priority", "database", "sql", "records")):
            if "high" in lower:
                sql = (
                    "SELECT id, equipment_id, complaint, category, priority, status "
                    "FROM maintenance_complaints WHERE priority = 'High'"
                )
            elif "equipment" in lower:
                sql = "SELECT equipment_id, name, department, status, last_serviced FROM equipment"
            else:
                sql = "SELECT id, equipment_id, complaint, category, priority, status FROM maintenance_complaints"
            return LLMDecision(
                content=None,
                tool_calls=[
                    {
                        "id": "demo_sql_1",
                        "name": "sql_query",
                        "arguments": {"query": sql},
                    }
                ],
                mode="demo",
            )

        return LLMDecision(
            content=(
                "[Demo Mode] I can help with maintenance database queries, reading approved "
                "manuals (maintenance.txt, safety_checklist.txt), or calculating downtime cost."
            ),
            tool_calls=[],
            mode="demo",
        )

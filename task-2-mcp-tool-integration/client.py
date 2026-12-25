"""MCP client that connects to server.py over stdio, discovers tools, and runs an LLM loop."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_DIR = Path(__file__).resolve().parent
SERVER_SCRIPT = PROJECT_DIR / "server.py"
LOG_FILE = PROJECT_DIR / "logs" / "mcp_execution_logs.json"

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from llm_handler import SYSTEM_PROMPT, LLMHandler, mcp_tools_to_openai_tools  # noqa: E402


def append_execution_log(entry: dict[str, Any], log_path: Path = LOG_FILE) -> None:
    """Append a structured execution log record to logs/mcp_execution_logs.json."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if log_path.exists():
        try:
            existing = json.loads(log_path.read_text(encoding="utf-8"))
            if not isinstance(existing, list):
                existing = []
        except json.JSONDecodeError:
            existing = []
    else:
        existing = []

    existing.append(entry)
    log_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")


def _extract_tool_text(call_result: Any) -> str:
    """Extract text payload from an MCP CallToolResult."""
    chunks: list[str] = []
    for item in getattr(call_result, "content", []) or []:
        text = getattr(item, "text", None)
        if text is not None:
            chunks.append(text)
    return "\n".join(chunks) if chunks else json.dumps({"ok": False, "message": "Empty tool response."})


async def run_query_with_mcp(
    user_query: str,
    demo_mode: bool = False,
    max_turns: int = 5,
    log_path: Path = LOG_FILE,
) -> dict[str, Any]:
    """Connect to the local MCP server, discover tools, and answer a single user query."""
    llm = LLMHandler(demo_mode=demo_mode)

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_SCRIPT)],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Dynamically discover tools and schemas exposed by the MCP server.
            tools_response = await session.list_tools()
            discovered_tools = tools_response.tools
            openai_tools = mcp_tools_to_openai_tools(discovered_tools)
            discovered_names = [t.name for t in discovered_tools]

            messages: list[dict[str, Any]] = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_query},
            ]

            tool_trace: list[dict[str, Any]] = []
            final_answer = ""

            for _ in range(max_turns):
                decision = llm.choose_next_step(messages, openai_tools)

                if not decision.tool_calls:
                    final_answer = decision.content or ""
                    break

                if decision.raw_message is not None:
                    messages.append(decision.raw_message)
                else:
                    messages.append(
                        {
                            "role": "assistant",
                            "content": decision.content or "",
                            "tool_calls": [
                                {
                                    "id": call["id"],
                                    "type": "function",
                                    "function": {
                                        "name": call["name"],
                                        "arguments": json.dumps(call["arguments"]),
                                    },
                                }
                                for call in decision.tool_calls
                            ],
                        }
                    )

                for call in decision.tool_calls:
                    tool_name = call["name"]
                    tool_args = call["arguments"]

                    if tool_name not in discovered_names:
                        raw_output = json.dumps(
                            {
                                "ok": False,
                                "tool": tool_name,
                                "error": "UnknownTool",
                                "message": f"Tool '{tool_name}' is not exposed by the MCP server.",
                            }
                        )
                    else:
                        mcp_result = await session.call_tool(tool_name, arguments=tool_args)
                        raw_output = _extract_tool_text(mcp_result)

                    tool_trace.append(
                        {
                            "tool_name": tool_name,
                            "arguments": tool_args,
                            "output": raw_output,
                        }
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": call["id"],
                            "content": raw_output,
                        }
                    )

            record = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "mode": llm.provider,
                "user_query": user_query,
                "discovered_tools": discovered_names,
                "tool_calls": tool_trace,
                "final_response": final_answer,
            }
            append_execution_log(record, log_path=log_path)
            return record


async def list_server_tools() -> list[dict[str, Any]]:
    """Connect to the MCP server and return its registered tool names and schemas."""
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_SCRIPT)],
    )
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            response = await session.list_tools()
            return [
                {
                    "name": t.name,
                    "description": (t.description or "").strip(),
                    "inputSchema": getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {},
                }
                for t in response.tools
            ]


def main() -> None:
    parser = argparse.ArgumentParser(description="OpsFlo Task 2 MCP Client")
    parser.add_argument("--query", type=str, help="Run a single natural-language query.")
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="Connect to the MCP server and print discovered tools and schemas.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run with the offline deterministic router when no LLM API key is configured.",
    )
    args = parser.parse_args()

    if args.list_tools:
        tools = asyncio.run(list_server_tools())
        print(json.dumps(tools, indent=2))
        return

    if args.query:
        result = asyncio.run(run_query_with_mcp(args.query, demo_mode=args.demo))
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print("OpsFlo MCP Client (type 'exit' to quit)")
    if args.demo:
        print("Running in --demo mode (offline deterministic tool router).")
    while True:
        try:
            prompt = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if prompt.lower() in {"exit", "quit"}:
            break
        if not prompt:
            continue
        result = asyncio.run(run_query_with_mcp(prompt, demo_mode=args.demo))
        print(f"\nTools called: {[c['tool_name'] for c in result['tool_calls']]}")
        print(f"Assistant:\n{result['final_response']}")


if __name__ == "__main__":
    main()

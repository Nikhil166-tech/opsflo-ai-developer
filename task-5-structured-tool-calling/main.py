import argparse
import json
import sys
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from executor import execute_tool  # noqa: E402
from llm_handler import SYSTEM_PROMPT, ToolCallingLLM, build_tool_definitions  # noqa: E402
from logger import DEFAULT_LOG_PATH, log_execution  # noqa: E402


def run_request(
    user_query: str,
    demo_mode: bool = False,
    log_path: Path = DEFAULT_LOG_PATH,
) -> dict[str, Any]:
    llm = ToolCallingLLM(demo_mode=demo_mode)
    tools = build_tool_definitions()

    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_query},
    ]

    decision = llm.decide(messages, tools)

    if not decision.tool_calls:
        output = {
            "user_query": user_query,
            "mode": decision.provider,
            "model_decision": "no_tool_call",
            "selected_tool": None,
            "arguments": None,
            "execution": None,
            "status": "no_tool_needed",
            "final_response": decision.content or "",
        }
        log_execution(output, log_path=log_path)
        return output

    executions: list[dict[str, Any]] = []
    if decision.raw_message is not None:
        messages.append(decision.raw_message)
    else:
        messages.append(
            {
                "role": "assistant",
                "content": decision.content or "",
                "tool_calls": [
                    {
                        "id": c["id"],
                        "type": "function",
                        "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])},
                    }
                    for c in decision.tool_calls
                ],
            }
        )

    for call in decision.tool_calls:
        exec_result = execute_tool(call["name"], call["arguments"])
        executions.append(exec_result)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": call["id"],
                "content": json.dumps(exec_result),
            }
        )

    followup = llm.decide(messages, tools)
    first = executions[0]

    output = {
        "user_query": user_query,
        "mode": decision.provider,
        "model_decision": "tool_call",
        "selected_tool": first["tool_name"],
        "arguments": decision.tool_calls[0]["arguments"],
        "status": first["status"],
        "executions": executions,
        "final_response": followup.content or "",
    }
    log_execution(output, log_path=log_path)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="OpsFlo Task 5 Structured Tool Calling")
    parser.add_argument("--query", type=str, help="Run a single request.")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use offline deterministic router when no API key is configured.",
    )
    args = parser.parse_args()

    if args.query:
        result = run_request(args.query, demo_mode=args.demo)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print("OpsFlo Tool-Calling Assistant (type 'exit' to quit)")
    if args.demo:
        print("Running in --demo mode.")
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
        result = run_request(prompt, demo_mode=args.demo)
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

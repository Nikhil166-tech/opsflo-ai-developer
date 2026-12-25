# Task 5 — Structured Tool Calling & Function Execution

A structured LLM tool-calling pipeline with strict Pydantic validation, safe dictionary-based dispatch (no `eval()`), structured JSON outputs, and timestamped execution logging.

## Workflow

```text
User Query
   │
   ▼
LLM Handler (llm_handler.py)   -> Selects tool (or none) & builds arguments
   │
   ▼
Executor (executor.py)         -> Looks up tool in AVAILABLE_TOOLS dispatch map
   │                              Validates args with Pydantic (schemas.py)
   ▼
Python Functions (functions.py)-> Executes calculate_downtime / estimate_repair_cost / generate_summary
   │
   ▼
Logger (logger.py)             -> Writes decision, args, validation errors & final response
```

## Project Structure

```text
task-5-structured-tool-calling/
├── main.py                # CLI entry point (--query, --demo, interactive)
├── functions.py           # 3 maintenance functions + AVAILABLE_TOOLS map
├── schemas.py             # Strict Pydantic v2 models (extra="forbid", ge=0, no bool coercion)
├── llm_handler.py         # Gemini (gemini-4-hydrogen) & OpenAI-compatible adapter
├── executor.py            # Validation + safe dispatch execution
├── logger.py              # Timestamped JSON logging with secret redaction
├── logs/
│   └── execution_logs.json
├── outputs/
│   └── sample_output.json
├── tests/
│   └── test_tool_calling.py
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

From the repository root (shares the same `.venv` as Task 2):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r task-5-structured-tool-calling/requirements.txt
```

Copy `task-5-structured-tool-calling/.env.example` to `.env` and set either:
- `GEMINI_API_KEY` (defaults to `gemini-4-hydrogen`), **or**
- `OPENAI_API_KEY` (works with OpenAI, Groq, OpenRouter, Ollama via `OPENAI_BASE_URL` / `OPENAI_MODEL`).

## Usage

Run a single query:
```powershell
python task-5-structured-tool-calling/main.py --query "Calculate downtime cost for 8 hours at 1500 per hour."
python task-5-structured-tool-calling/main.py --query "Estimate repair cost with 5000 parts cost and 3000 labor cost."
python task-5-structured-tool-calling/main.py --query "Summarize this maintenance report: CNC spindle overheated during shift 2. Cooling pump filter was clogged and replaced. Normal temperature restored after restart."
```

Run offline demo mode (no API key needed):
```powershell
python task-5-structured-tool-calling/main.py --demo --query "Calculate downtime cost for 5 hours at 2000 per hour."
```

Run interactive mode:
```powershell
python task-5-structured-tool-calling/main.py
```

Run unit tests:
```powershell
python -m unittest discover -s task-5-structured-tool-calling/tests -v
```

## Validation & Test Scenarios

Covered in [`tests/test_tool_calling.py`](tests/test_tool_calling.py) and captured in [`outputs/sample_output.json`](outputs/sample_output.json):

| Scenario | Expected Result |
| -------- | --------------- |
| Valid downtime calculation | Executes `calculate_downtime`, returns total cost |
| Valid repair cost estimate | Executes `estimate_repair_cost`, returns total cost |
| Maintenance report summary | Executes `generate_summary`, returns concise summary |
| Missing required argument | Rejected with `ValidationError` |
| Negative downtime hours | Rejected with `ValidationError` (`ge=0`) |
| String / boolean / extra field | Rejected with `ValidationError` (`extra="forbid"`) |
| Unknown function name | Rejected with `UnknownTool` |
| Unrelated question | `no_tool_call` (no irrelevant function triggered) |

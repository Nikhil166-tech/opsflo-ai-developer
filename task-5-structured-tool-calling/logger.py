import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_LOG_PATH = Path(__file__).resolve().parent / "logs" / "execution_logs.json"


def _scrub_secrets(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: ("[REDACTED]" if any(s in k.lower() for s in ("api_key", "secret", "token", "password")) else _scrub_secrets(v))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_scrub_secrets(item) for item in value]
    return value


def log_execution(entry: dict[str, Any], log_path: Path = DEFAULT_LOG_PATH) -> dict[str, Any]:
    """Append a timestamped execution log entry without storing secrets."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **_scrub_secrets(entry),
    }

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

    existing.append(record)
    log_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    return record

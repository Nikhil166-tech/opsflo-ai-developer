import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from executor import execute_tool  # noqa: E402
from logger import log_execution  # noqa: E402
from main import run_request  # noqa: E402


class TestExecutorValidation(unittest.TestCase):
    def test_valid_downtime(self) -> None:
        out = execute_tool("calculate_downtime", {"hours": 5, "cost_per_hour": 2000})
        self.assertEqual(out["status"], "success")
        self.assertEqual(out["result"]["total_cost"], 10000.0)

    def test_valid_repair_cost(self) -> None:
        out = execute_tool("estimate_repair_cost", {"parts_cost": 5000, "labor_cost": 3000})
        self.assertEqual(out["status"], "success")
        self.assertEqual(out["result"]["total_repair_cost"], 8000.0)

    def test_valid_summary(self) -> None:
        report = (
            "Hydraulic press #2 stopped due to main breaker trip. "
            "Electrician applied lockout and replaced the faulty relay. "
            "Machine returned to normal service after 4 hours."
        )
        out = execute_tool("generate_summary", {"report_text": report, "max_sentences": 2})
        self.assertEqual(out["status"], "success")
        self.assertEqual(out["result"]["sentences_used"], 2)
        self.assertIn("breaker trip", out["result"]["summary"])

    def test_rejects_negative_hours(self) -> None:
        out = execute_tool("calculate_downtime", {"hours": -3, "cost_per_hour": 1500})
        self.assertEqual(out["status"], "validation_error")

    def test_rejects_string_numbers_and_booleans(self) -> None:
        out1 = execute_tool("calculate_downtime", {"hours": "five", "cost_per_hour": 2000})
        out2 = execute_tool("calculate_downtime", {"hours": True, "cost_per_hour": 2000})
        self.assertEqual(out1["status"], "validation_error")
        self.assertEqual(out2["status"], "validation_error")

    def test_rejects_missing_required_field(self) -> None:
        out = execute_tool("estimate_repair_cost", {"parts_cost": 5000})
        self.assertEqual(out["status"], "validation_error")

    def test_rejects_extra_unexpected_field(self) -> None:
        out = execute_tool("calculate_downtime", {"hours": 2, "cost_per_hour": 1000, "hack": 1})
        self.assertEqual(out["status"], "validation_error")

    def test_rejects_unknown_tool_name(self) -> None:
        out = execute_tool("run_shell", {"cmd": "ls"})
        self.assertEqual(out["status"], "error")
        self.assertEqual(out["error_type"], "UnknownTool")

    def test_rejects_non_dict_arguments(self) -> None:
        out = execute_tool("calculate_downtime", None)
        self.assertEqual(out["status"], "error")
        self.assertEqual(out["error_type"], "InvalidArgumentsType")


class TestWorkflowAndLogging(unittest.TestCase):
    def test_unrelated_query_skips_tool_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "logs.json"
            out = run_request("Who invented the telephone?", demo_mode=True, log_path=log_file)
            self.assertEqual(out["model_decision"], "no_tool_call")
            self.assertIsNone(out["selected_tool"])
            entries = json.loads(log_file.read_text(encoding="utf-8"))
            self.assertEqual(len(entries), 1)

    def test_logger_redacts_secret_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "logs.json"
            record = log_execution({"user_query": "test", "api_key": "sk-secret"}, log_path=log_file)
            self.assertEqual(record["api_key"], "[REDACTED]")


if __name__ == "__main__":
    unittest.main()

"""Unit tests for Task 2 MCP tools (SQL, file reading, and calculator)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from database.init_db import init_database  # noqa: E402
from tools.calculator_tool import calculate_downtime  # noqa: E402
from tools.file_tool import read_approved_file  # noqa: E402
from tools.sql_tool import run_read_only_query, validate_select_query  # noqa: E402


class TestSQLTool(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_database()

    def test_valid_select_high_priority(self) -> None:
        result = run_read_only_query(
            "SELECT id, equipment_id, priority FROM maintenance_complaints WHERE priority = 'High'"
        )
        self.assertGreaterEqual(result["row_count"], 1)
        self.assertTrue(all(row["priority"] == "High" for row in result["rows"]))

    def test_blocks_delete_statement(self) -> None:
        with self.assertRaises(ValueError):
            validate_select_query("DELETE FROM maintenance_complaints WHERE id = 1")

    def test_blocks_stacked_queries(self) -> None:
        with self.assertRaises(ValueError):
            validate_select_query("SELECT * FROM equipment; DROP TABLE equipment")

    def test_blocks_sql_comments(self) -> None:
        with self.assertRaises(ValueError):
            validate_select_query("SELECT * FROM equipment -- bypass")

    def test_blocks_disallowed_table(self) -> None:
        with self.assertRaises(ValueError):
            validate_select_query("SELECT * FROM sqlite_master")


class TestFileTool(unittest.TestCase):
    def test_reads_approved_manual(self) -> None:
        result = read_approved_file("maintenance.txt")
        self.assertEqual(result["file_name"], "maintenance.txt")
        self.assertIn("Routine Inspection Procedure", result["content"])

    def test_blocks_path_traversal(self) -> None:
        with self.assertRaises(ValueError):
            read_approved_file("../server.py")

    def test_blocks_absolute_path(self) -> None:
        with self.assertRaises(ValueError):
            read_approved_file(str(Path(__file__).resolve()))

    def test_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            read_approved_file("does_not_exist.txt")


class TestCalculatorTool(unittest.TestCase):
    def test_valid_downtime_calculation(self) -> None:
        result = calculate_downtime(5, 2000)
        self.assertEqual(result["total_cost"], 10000.0)
        self.assertEqual(result["currency"], "INR")

    def test_zero_hours_allowed(self) -> None:
        result = calculate_downtime(0, 1500)
        self.assertEqual(result["total_cost"], 0.0)

    def test_rejects_negative_inputs(self) -> None:
        with self.assertRaises(ValueError):
            calculate_downtime(-2, 1500)
        with self.assertRaises(ValueError):
            calculate_downtime(2, -100)

    def test_rejects_boolean_and_nan(self) -> None:
        with self.assertRaises(ValueError):
            calculate_downtime(True, 100)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            calculate_downtime(float("nan"), 100)


if __name__ == "__main__":
    unittest.main()

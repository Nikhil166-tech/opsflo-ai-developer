"""Seed script to create the local SQLite database for Task 2 (MCP Server)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "sample.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS equipment (
    equipment_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    status TEXT NOT NULL,
    last_serviced TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS maintenance_complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    equipment_id TEXT NOT NULL,
    complaint TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('Electrical', 'Mechanical', 'Sensor', 'Unknown')),
    priority TEXT NOT NULL CHECK (priority IN ('Low', 'Medium', 'High')),
    status TEXT NOT NULL DEFAULT 'Open',
    estimated_downtime_hours REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (equipment_id) REFERENCES equipment (equipment_id)
);
"""

SAMPLE_EQUIPMENT = [
    ("EQ-101", "CNC Milling Machine #1", "Machining", "Needs Maintenance", "2026-11-18"),
    ("EQ-102", "Conveyor Belt A", "Packaging", "Operational", "2026-12-05"),
    ("EQ-103", "Hydraulic Press #2", "Stamping", "Stopped", "2026-10-30"),
    ("EQ-104", "Rotary Air Compressor", "Utilities", "Operational", "2026-12-12"),
    ("EQ-105", "Robotic Welding Arm #3", "Assembly", "Needs Inspection", "2026-11-29"),
]

SAMPLE_COMPLAINTS = [
    (
        "EQ-103",
        "Main motor breaker tripped repeatedly and burning smell noticed near control panel.",
        "Electrical",
        "High",
        "Open",
        6.5,
        "2026-12-24 08:15:00",
    ),
    (
        "EQ-101",
        "Spindle bearing emitting loud grinding noise and vibration above 5.2 mm/s.",
        "Mechanical",
        "High",
        "In Progress",
        4.0,
        "2026-12-24 11:30:00",
    ),
    (
        "EQ-105",
        "Optical proximity sensor reports intermittent false obstacles during welding cycle.",
        "Sensor",
        "Medium",
        "Open",
        2.0,
        "2026-12-24 15:45:00",
    ),
    (
        "EQ-102",
        "Minor belt alignment drift on roller #4; production continuing at normal speed.",
        "Mechanical",
        "Low",
        "Open",
        0.5,
        "2026-12-25 06:20:00",
    ),
    (
        "EQ-104",
        "Temperature gauge fluctuates slightly near 68C but stabilizes after 5 minutes.",
        "Sensor",
        "Medium",
        "Scheduled",
        1.5,
        "2026-12-25 09:10:00",
    ),
    (
        "EQ-101",
        "Operator reported machine felt slightly sluggish this morning without error codes.",
        "Unknown",
        "Low",
        "Open",
        0.0,
        "2026-12-25 10:05:00",
    ),
]


def init_database(db_path: Path = DB_PATH) -> Path:
    """Create and seed the SQLite database idempotently."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.executemany(
            """
            INSERT OR IGNORE INTO equipment (equipment_id, name, department, status, last_serviced)
            VALUES (?, ?, ?, ?, ?)
            """,
            SAMPLE_EQUIPMENT,
        )
        existing_count = conn.execute("SELECT COUNT(*) FROM maintenance_complaints").fetchone()[0]
        if existing_count == 0:
            conn.executemany(
                """
                INSERT INTO maintenance_complaints
                    (equipment_id, complaint, category, priority, status, estimated_downtime_hours, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                SAMPLE_COMPLAINTS,
            )
        conn.commit()
    return db_path


if __name__ == "__main__":
    created = init_database()
    print(f"Initialized SQLite database at: {created}")

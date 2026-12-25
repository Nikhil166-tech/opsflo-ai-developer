"""Sandboxed file reading tool for the Task 2 MCP server."""

from __future__ import annotations

from pathlib import Path
from typing import Any

DEFAULT_ALLOWED_DIR = Path(__file__).resolve().parent.parent / "sample_files"
ALLOWED_EXTENSIONS = frozenset({".txt", ".md", ".csv", ".json"})
MAX_FILE_BYTES = 100_000


def _resolve_safe_path(file_name: str, allowed_dir: Path) -> Path:
    """Resolve a relative file name and guarantee it stays within allowed_dir."""
    if not isinstance(file_name, str) or not file_name.strip():
        raise ValueError("file_path must be a non-empty string.")

    base_dir = allowed_dir.resolve()
    candidate_raw = Path(file_name.strip())

    if candidate_raw.is_absolute():
        raise ValueError("Absolute file paths are not allowed. Provide a relative file name inside sample_files/.")

    resolved = (base_dir / candidate_raw).resolve()
    if not resolved.is_relative_to(base_dir):
        raise ValueError("Path traversal detected. Access is restricted to the approved sample_files/ directory.")

    if resolved.suffix.lower() not in ALLOWED_EXTENSIONS:
        allowed_list = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f"Unsupported file extension '{resolved.suffix}'. Allowed: {allowed_list}.")

    if not resolved.exists() or not resolved.is_file():
        raise FileNotFoundError(f"Approved file not found: {file_name}")

    return resolved


def list_approved_files(allowed_dir: Path = DEFAULT_ALLOWED_DIR) -> list[str]:
    """List readable file names inside the approved directory."""
    base_dir = allowed_dir.resolve()
    if not base_dir.exists():
        return []
    return sorted(
        p.name
        for p in base_dir.iterdir()
        if p.is_file() and p.suffix.lower() in ALLOWED_EXTENSIONS
    )


def read_approved_file(file_path: str, allowed_dir: Path = DEFAULT_ALLOWED_DIR) -> dict[str, Any]:
    """Read and return the contents of an approved text file."""
    target = _resolve_safe_path(file_path, allowed_dir)
    size_bytes = target.stat().st_size

    if size_bytes > MAX_FILE_BYTES:
        raise ValueError(f"File '{target.name}' exceeds maximum readable size of {MAX_FILE_BYTES} bytes.")

    content = target.read_text(encoding="utf-8")
    return {
        "file_name": target.name,
        "size_bytes": size_bytes,
        "content": content,
    }

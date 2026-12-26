"""Tool-call logging utilities for QuickBite AI Support Agent."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent
LOG_DIR = PROJECT_ROOT / "logs"
TOOL_LOG_FILE = LOG_DIR / "tool_calls.log"

# Keeps an in-memory trace of tool calls made during the current run/turn
# so the CLI and automated test runner can inspect them directly.
_session_tool_calls: list[dict[str, Any]] = []


def log_tool_call(
    tool_name: str,
    tool_input: dict[str, Any],
    tool_output: Any,
    log_file: Path = TOOL_LOG_FILE,
) -> dict[str, Any]:
    """Record a single tool invocation to disk and in-memory session history."""
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool_name": tool_name,
        "input": tool_input,
        "output": tool_output,
    }

    _session_tool_calls.append(entry)

    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with log_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as exc:
        # Never break customer support responses if logging to disk fails.
        print(f"[WARN] Could not write tool log: {exc}")

    return entry


def get_session_tool_calls() -> list[dict[str, Any]]:
    """Return a copy of tool calls recorded since the last clear."""
    return list(_session_tool_calls)


def clear_session_tool_calls() -> None:
    """Clear the in-memory session tool call buffer (does not delete log file)."""
    _session_tool_calls.clear()

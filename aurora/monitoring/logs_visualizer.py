"""Logs Visualiser – renders log and metric data for display in the Streamlit UI."""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.monitoring.logs_visualizer")


class LogsVisualizer:
    """Parse Aurora log files and format them for display."""

    def __init__(self, log_dir: str = "aurora/outputs/logs") -> None:
        self.log_dir = Path(log_dir)

    def get_recent_logs(self, n: int = 100, level: Optional[str] = None) -> List[Dict[str, str]]:
        """Return the last *n* log entries, optionally filtered by *level*.

        Args:
            n:     Maximum number of entries.
            level: Optional log level filter (``"INFO"``, ``"ERROR"``, etc.).

        Returns:
            List of parsed log entry dicts.
        """
        log_file = self.log_dir / "aurora.log"
        if not log_file.exists():
            return []

        try:
            lines = log_file.read_text(encoding="utf-8").splitlines()
        except Exception as exc:  # noqa: BLE001
            logger.error("Could not read log file: %s", exc)
            return []

        parsed = [self._parse_line(line) for line in lines[-n * 2:]]
        parsed = [p for p in parsed if p]

        if level:
            parsed = [p for p in parsed if p.get("level", "").upper() == level.upper()]

        return parsed[-n:]

    def get_agent_logs(self, agent_name: str, n: int = 50) -> List[Dict[str, str]]:
        """Filter logs to entries from a specific agent.

        Args:
            agent_name: Agent name to filter by.
            n:          Maximum number of entries.

        Returns:
            Filtered log entries.
        """
        all_logs = self.get_recent_logs(n=n * 5)
        return [l for l in all_logs if agent_name in l.get("logger", "")][-n:]

    def get_error_summary(self) -> Dict[str, Any]:
        """Return a count of errors and warnings from recent logs."""
        logs = self.get_recent_logs(n=500)
        errors = [l for l in logs if l.get("level") == "ERROR"]
        warnings = [l for l in logs if l.get("level") == "WARNING"]
        return {
            "error_count": len(errors),
            "warning_count": len(warnings),
            "recent_errors": errors[-5:],
        }

    def _parse_line(self, line: str) -> Optional[Dict[str, str]]:
        # Expected format: 2024-01-01 12:00:00 | INFO     | aurora.agents.x | message
        pattern = r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*\|\s*(\w+)\s*\|\s*([\w.]+)\s*\|\s*(.+)$"
        match = re.match(pattern, line)
        if not match:
            return None
        return {
            "timestamp": match.group(1),
            "level": match.group(2).strip(),
            "logger": match.group(3).strip(),
            "message": match.group(4).strip(),
        }

    def to_dataframe(self, logs: List[Dict[str, str]]) -> Any:
        """Convert log entries to a pandas DataFrame.

        Args:
            logs: List of log entry dicts.

        Returns:
            :class:`pandas.DataFrame`.
        """
        try:
            import pandas as pd
            return pd.DataFrame(logs)
        except ImportError:
            logger.warning("pandas not available; returning raw list.")
            return logs

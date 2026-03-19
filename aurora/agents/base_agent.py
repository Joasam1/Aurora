"""Abstract base class for all Aurora agents."""
from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class BaseAgent(ABC):
    """Abstract base class every Aurora agent must inherit from.

    Subclasses implement :meth:`run` and :meth:`get_name`.  All shared
    infrastructure (logging, output formatting, result history) lives here.
    """

    def __init__(self, config: Optional[Any] = None) -> None:
        self.config = config
        self._results: List[Dict[str, Any]] = []
        self.logger = logging.getLogger(f"aurora.agents.{self.get_name()}")

    # ── Abstract interface ───────────────────────────────────────────────────

    @abstractmethod
    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's primary function.

        Args:
            task: A dictionary describing the work to perform.  Must contain
                  at minimum a ``"query"`` or ``"topic"`` key.

        Returns:
            A dictionary with at minimum ``"agent"``, ``"status"``, and
            ``"result"`` keys.
        """

    @abstractmethod
    def get_name(self) -> str:
        """Return the canonical snake_case name of this agent."""

    # ── Shared helpers ───────────────────────────────────────────────────────

    def log_result(self, result: Dict[str, Any]) -> None:
        """Append *result* to the internal history and emit a log entry."""
        result.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
        result.setdefault("agent", self.get_name())
        self._results.append(result)
        status = result.get("status", "unknown")
        self.logger.info("Agent %s completed with status=%s", self.get_name(), status)

    def format_output(
        self,
        content: Any,
        status: str = "success",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Wrap *content* in a standard Aurora response envelope.

        Args:
            content: The primary payload (string, list, dict, …).
            status:  ``"success"`` | ``"error"`` | ``"partial"``.
            metadata: Optional extra key/value pairs to merge into the envelope.

        Returns:
            Standardised result dictionary.
        """
        envelope: Dict[str, Any] = {
            "agent": self.get_name(),
            "status": status,
            "result": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if metadata:
            envelope.update(metadata)
        return envelope

    def get_history(self) -> List[Dict[str, Any]]:
        """Return all results produced by this agent in the current session."""
        return list(self._results)

    def reset(self) -> None:
        """Clear the in-session result history."""
        self._results.clear()
        self.logger.debug("Agent %s history cleared.", self.get_name())

    def validate_task(self, task: Dict[str, Any], required_keys: List[str]) -> None:
        """Raise :class:`ValueError` if *task* is missing any *required_keys*."""
        missing = [k for k in required_keys if k not in task]
        if missing:
            raise ValueError(
                f"Agent '{self.get_name()}' received task missing required keys: {missing}"
            )

"""Performance Tracker – measures agent and pipeline execution times."""
from __future__ import annotations

import logging
import time
from collections import defaultdict
from contextlib import contextmanager
from typing import Any, Dict, Generator, List, Optional

logger = logging.getLogger("aurora.monitoring.performance_tracker")


class PerformanceTracker:
    """Track execution times and resource usage for Aurora agents."""

    def __init__(self) -> None:
        self._timings: Dict[str, List[float]] = defaultdict(list)
        self._active: Dict[str, float] = {}

    @contextmanager
    def track(self, name: str) -> Generator[None, None, None]:
        """Context manager that records the wall-clock duration of a block.

        Args:
            name: Label for the tracked operation.

        Yields:
            Nothing.
        """
        start = time.perf_counter()
        try:
            yield
        finally:
            elapsed = time.perf_counter() - start
            self._timings[name].append(elapsed)
            logger.debug("'%s' completed in %.3f s", name, elapsed)

    def start(self, name: str) -> None:
        """Start a named timer."""
        self._active[name] = time.perf_counter()

    def stop(self, name: str) -> float:
        """Stop a named timer and record the elapsed time.

        Args:
            name: Label used in :meth:`start`.

        Returns:
            Elapsed seconds, or -1.0 if the timer was not started.
        """
        if name not in self._active:
            logger.warning("Timer '%s' was never started.", name)
            return -1.0
        elapsed = time.perf_counter() - self._active.pop(name)
        self._timings[name].append(elapsed)
        return elapsed

    def get_stats(self, name: Optional[str] = None) -> Dict[str, Any]:
        """Return timing statistics.

        Args:
            name: If provided, return stats for that operation only.

        Returns:
            Dict with ``"mean"``, ``"min"``, ``"max"``, ``"total"``, ``"count"``
            for each tracked name (or just the specified one).
        """
        if name:
            return self._compute_stats(name, self._timings.get(name, []))

        return {n: self._compute_stats(n, times) for n, times in self._timings.items()}

    def reset(self) -> None:
        """Clear all recorded timings."""
        self._timings.clear()
        self._active.clear()

    @staticmethod
    def _compute_stats(name: str, times: List[float]) -> Dict[str, Any]:
        if not times:
            return {"name": name, "count": 0}
        return {
            "name": name,
            "count": len(times),
            "mean": sum(times) / len(times),
            "min": min(times),
            "max": max(times),
            "total": sum(times),
        }

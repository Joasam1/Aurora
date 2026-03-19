"""Task Manager – priority-queue based task scheduling for Aurora."""
from __future__ import annotations

import heapq
import logging
import uuid
from datetime import datetime, timezone
from enum import IntEnum
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.core.task_manager")


class Priority(IntEnum):
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


class TaskStatus:
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"


class TaskManager:
    """Manage a priority-ordered queue of Aurora tasks.

    Tasks are plain dictionaries.  Required keys:

    * ``"type"``  – a short string identifying the task kind (e.g. ``"literature_review"``).
    * ``"payload"`` – arbitrary dict passed to the executing agent.

    Optional keys:

    * ``"priority"`` – integer 0-3 (default :attr:`Priority.NORMAL`).
    * ``"id"``       – explicit task id (auto-generated if absent).
    """

    def __init__(self) -> None:
        self._heap: List[tuple] = []   # (priority, sequence, task_id)
        self._tasks: Dict[str, Dict[str, Any]] = {}
        self._sequence: int = 0        # tie-breaker for equal priorities

    # ── Public API ───────────────────────────────────────────────────────────

    def add_task(self, task: Dict[str, Any]) -> str:
        """Enqueue a task and return its ID.

        Args:
            task: Task dictionary.  ``"type"`` is required.

        Returns:
            The task's UUID string.
        """
        if "type" not in task:
            raise ValueError("Task must include a 'type' key.")

        task_id = task.get("id") or str(uuid.uuid4())
        priority = int(task.get("priority", Priority.NORMAL))

        record: Dict[str, Any] = {
            **task,
            "id": task_id,
            "priority": priority,
            "status": TaskStatus.PENDING,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._tasks[task_id] = record
        heapq.heappush(self._heap, (priority, self._sequence, task_id))
        self._sequence += 1
        logger.debug("Task %s enqueued (priority=%d).", task_id, priority)
        return task_id

    def get_next_task(self) -> Optional[Dict[str, Any]]:
        """Dequeue and return the highest-priority pending task.

        Returns:
            The task dictionary (status set to ``"running"``), or ``None`` if
            the queue is empty.
        """
        while self._heap:
            _, _, task_id = heapq.heappop(self._heap)
            task = self._tasks.get(task_id)
            if task and task["status"] == TaskStatus.PENDING:
                task["status"] = TaskStatus.RUNNING
                task["started_at"] = datetime.now(timezone.utc).isoformat()
                logger.debug("Task %s started.", task_id)
                return task
        return None

    def mark_complete(self, task_id: str, result: Optional[Dict[str, Any]] = None) -> None:
        """Mark a task as successfully completed.

        Args:
            task_id: The task's UUID.
            result:  Optional result payload to store on the task record.
        """
        self._update_status(task_id, TaskStatus.COMPLETE, result)

    def mark_failed(self, task_id: str, error: Optional[str] = None) -> None:
        """Mark a task as failed.

        Args:
            task_id: The task's UUID.
            error:   Optional error message.
        """
        self._update_status(task_id, TaskStatus.FAILED, {"error": error})

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Return the task record for *task_id*, or ``None`` if unknown."""
        return self._tasks.get(task_id)

    def list_tasks(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return all tasks, optionally filtered by *status*."""
        tasks = list(self._tasks.values())
        if status:
            tasks = [t for t in tasks if t["status"] == status]
        return tasks

    def pending_count(self) -> int:
        """Return the number of pending tasks."""
        return sum(1 for t in self._tasks.values() if t["status"] == TaskStatus.PENDING)

    def clear_completed(self) -> int:
        """Remove all completed/failed tasks and return the count removed."""
        done = [tid for tid, t in self._tasks.items() if t["status"] in (TaskStatus.COMPLETE, TaskStatus.FAILED)]
        for tid in done:
            del self._tasks[tid]
        logger.debug("Cleared %d completed/failed tasks.", len(done))
        return len(done)

    # ── Internal ─────────────────────────────────────────────────────────────

    def _update_status(self, task_id: str, status: str, data: Optional[Dict[str, Any]]) -> None:
        task = self._tasks.get(task_id)
        if not task:
            logger.warning("Unknown task_id: %s", task_id)
            return
        task["status"] = status
        task["finished_at"] = datetime.now(timezone.utc).isoformat()
        if data:
            task["result"] = data
        logger.debug("Task %s → %s.", task_id, status)

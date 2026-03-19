"""Workflow Monitor – tracks the state of running and completed workflows."""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.monitoring.workflow_monitor")


class WorkflowMonitor:
    """Record and inspect workflow execution history."""

    def __init__(self) -> None:
        self._workflows: List[Dict[str, Any]] = []
        self._current: Optional[Dict[str, Any]] = None

    def start_workflow(self, workflow_id: str, steps: List[str], context: Dict[str, Any]) -> None:
        """Register a new workflow run.

        Args:
            workflow_id: Unique identifier for this run.
            steps:       Ordered list of agent names.
            context:     Initial context dict (metadata only; large data excluded).
        """
        record: Dict[str, Any] = {
            "id": workflow_id,
            "steps": steps,
            "status": "running",
            "started_at": datetime.now(timezone.utc).isoformat(),
            "finished_at": None,
            "step_statuses": {step: "pending" for step in steps},
            "query": context.get("query", ""),
        }
        self._workflows.append(record)
        self._current = record
        logger.info("Workflow %s started (%d steps).", workflow_id, len(steps))

    def update_step(self, workflow_id: str, step: str, status: str) -> None:
        """Update the status of a specific step.

        Args:
            workflow_id: Target workflow identifier.
            step:        Agent step name.
            status:      New status string.
        """
        record = self._find(workflow_id)
        if record:
            record["step_statuses"][step] = status

    def complete_workflow(self, workflow_id: str, success: bool = True) -> None:
        """Mark a workflow as complete.

        Args:
            workflow_id: Target workflow identifier.
            success:     Whether all steps succeeded.
        """
        record = self._find(workflow_id)
        if record:
            record["status"] = "success" if success else "failed"
            record["finished_at"] = datetime.now(timezone.utc).isoformat()
            logger.info("Workflow %s → %s.", workflow_id, record["status"])

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Return recent workflow records.

        Args:
            limit: Maximum number of records to return.

        Returns:
            List of workflow record dicts (most recent first).
        """
        return list(reversed(self._workflows[-limit:]))

    def get_summary(self) -> Dict[str, Any]:
        """Return aggregate statistics across all recorded workflows."""
        total = len(self._workflows)
        succeeded = sum(1 for w in self._workflows if w["status"] == "success")
        failed = sum(1 for w in self._workflows if w["status"] == "failed")
        return {
            "total_workflows": total,
            "succeeded": succeeded,
            "failed": failed,
            "running": total - succeeded - failed,
        }

    def _find(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        for w in self._workflows:
            if w["id"] == workflow_id:
                return w
        logger.warning("Workflow id %s not found.", workflow_id)
        return None

"""Tests for the AuroraEngine and related core components."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from aurora.core.aurora_engine import AuroraEngine
from aurora.core.agent_orchestrator import AgentOrchestrator
from aurora.core.task_manager import TaskManager, Priority
from aurora.core.llm_router import LLMRouter
from aurora.core.config import Config


# ── Config ────────────────────────────────────────────────────────────────────

def test_config_default_mode():
    cfg = Config()
    assert cfg.mode in ("core", "local", "nexus")


def test_config_explicit_mode():
    cfg = Config(mode="nexus")
    assert cfg.mode == "nexus"


def test_config_as_dict():
    cfg = Config(mode="core")
    d = cfg.as_dict()
    assert isinstance(d, dict)


# ── TaskManager ───────────────────────────────────────────────────────────────

def test_task_manager_add_and_get():
    tm = TaskManager()
    task_id = tm.add_task({"type": "literature_review", "query": "climate"})
    assert task_id is not None
    task = tm.get_next_task()
    assert task is not None
    assert task["type"] == "literature_review"
    assert task["status"] == "running"


def test_task_manager_priority_ordering():
    tm = TaskManager()
    tm.add_task({"type": "a", "priority": Priority.LOW})
    tm.add_task({"type": "b", "priority": Priority.CRITICAL})
    tm.add_task({"type": "c", "priority": Priority.NORMAL})

    first = tm.get_next_task()
    assert first["type"] == "b"  # CRITICAL = 0


def test_task_manager_mark_complete():
    tm = TaskManager()
    task_id = tm.add_task({"type": "test"})
    tm.get_next_task()
    tm.mark_complete(task_id, result={"output": "done"})
    task = tm.get_task(task_id)
    assert task["status"] == "complete"


def test_task_manager_missing_type():
    tm = TaskManager()
    with pytest.raises(ValueError):
        tm.add_task({"query": "no type here"})


def test_task_manager_pending_count():
    tm = TaskManager()
    tm.add_task({"type": "a"})
    tm.add_task({"type": "b"})
    assert tm.pending_count() == 2


def test_task_manager_clear_completed():
    tm = TaskManager()
    tid = tm.add_task({"type": "x"})
    tm.get_next_task()
    tm.mark_complete(tid)
    removed = tm.clear_completed()
    assert removed == 1
    assert tm.pending_count() == 0


# ── LLMRouter ────────────────────────────────────────────────────────────────

def test_llm_router_get_stats():
    router = LLMRouter()
    assert router.get_stats()["total_calls"] == 0


def test_llm_router_falls_back_to_local_when_no_key():
    router = LLMRouter()
    with patch.dict("os.environ", {"OPENAI_API_KEY": ""}, clear=False):
        with patch.object(router, "use_local", return_value="local response") as mock_local:
            result = router.route("test prompt", mode="core")
            mock_local.assert_called_once()
            assert result == "local response"


# ── AgentOrchestrator ─────────────────────────────────────────────────────────

def test_orchestrator_register_and_list():
    orch = AgentOrchestrator()
    from aurora.agents.core.paper_analyzer import PaperAnalyzer

    agent = PaperAnalyzer()
    orch.register_agent(agent)
    assert "paper_analyzer" in orch.get_active_agents()


def test_orchestrator_execute_workflow():
    orch = AgentOrchestrator()
    from aurora.agents.core.paper_analyzer import PaperAnalyzer

    orch.register_agent(PaperAnalyzer())
    context = {"query": "test", "papers": [{"text": "We find that X affects Y.", "title": "Test"}]}
    result = orch.execute_workflow(["paper_analyzer"], context)
    assert "paper_analyzer_result" in result
    assert "workflow_trace" in result


def test_orchestrator_skips_missing_agent():
    orch = AgentOrchestrator()
    context = {"query": "test"}
    result = orch.execute_workflow(["nonexistent_agent"], context)
    assert result["workflow_trace"][0]["status"] == "skipped"


# ── AuroraEngine ─────────────────────────────────────────────────────────────

def test_engine_initialize():
    engine = AuroraEngine()
    engine.initialize(mode="core")
    status = engine.get_status()
    assert status["initialized"] is True
    assert status["mode"] == "core"
    assert len(status["active_agents"]) > 0


def test_engine_run_task():
    engine = AuroraEngine()
    engine.initialize(mode="core")
    result = engine.run_task({
        "type": "literature_review",
        "query": "machine learning in healthcare",
        "papers": [],
    })
    assert "workflow_trace" in result


def test_engine_get_status_before_init():
    engine = AuroraEngine()
    status = engine.get_status()
    assert status["initialized"] is False

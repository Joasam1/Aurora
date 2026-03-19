"""Aurora Engine – central coordinator for the research assistant."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.core.config import Config
from aurora.core.agent_orchestrator import AgentOrchestrator
from aurora.core.llm_router import LLMRouter
from aurora.core.task_manager import TaskManager

logger = logging.getLogger("aurora.core.engine")


class AuroraEngine:
    """Top-level coordinator that wires together configuration, agents, and
    the task queue.

    Usage::

        engine = AuroraEngine()
        engine.initialize(mode="core")
        result = engine.run_task({"type": "literature_review", "query": "..."})
    """

    def __init__(self) -> None:
        self.config: Optional[Config] = None
        self.orchestrator: AgentOrchestrator = AgentOrchestrator()
        self.llm_router: LLMRouter = LLMRouter()
        self.task_manager: TaskManager = TaskManager()
        self._mode: str = "core"
        self._initialized: bool = False

    # ── Lifecycle ─────────────────────────────────────────────────────────────

    def initialize(self, mode: str = "core") -> None:
        """Configure the engine and register agents for *mode*.

        Args:
            mode: One of ``"core"``, ``"local"``, or ``"nexus"``.
        """
        self._mode = mode
        self.config = Config(mode=mode)
        self.llm_router = LLMRouter(config=self.config)
        self._register_agents_for_mode(mode)
        self._initialized = True
        logger.info("AuroraEngine initialized in '%s' mode.", mode)

    def _register_agents_for_mode(self, mode: str) -> None:
        """Lazy-import and register agents appropriate for *mode*."""
        # Core agents – always loaded
        from aurora.agents.core.paper_analyzer import PaperAnalyzer
        from aurora.agents.core.knowledge_synthesizer import KnowledgeSynthesizer
        from aurora.agents.core.literature_writer import LiteratureWriter
        from aurora.agents.core.citation_agent import CitationAgent
        from aurora.agents.research.research_planner import ResearchPlanner
        from aurora.agents.intelligence.gap_detector import GapDetector
        from aurora.agents.intelligence.hypothesis_generator import HypothesisGenerator
        from aurora.agents.intelligence.concept_mapper import ConceptMapper

        for agent_cls in (
            PaperAnalyzer, KnowledgeSynthesizer, LiteratureWriter, CitationAgent,
            ResearchPlanner, GapDetector, HypothesisGenerator, ConceptMapper,
        ):
            self.orchestrator.register_agent(agent_cls(config=self.config))

        if mode in ("local", "nexus"):
            from aurora.agents.research.literature_discovery import LiteratureDiscovery
            from aurora.agents.research.paper_collector import PaperCollector
            from aurora.agents.intelligence.variable_extractor import VariableExtractor
            from aurora.agents.intelligence.trend_detector import TrendDetector
            from aurora.agents.integrations.web_search_agent import WebSearchAgent

            for agent_cls in (
                LiteratureDiscovery, PaperCollector, VariableExtractor,
                TrendDetector, WebSearchAgent,
            ):
                self.orchestrator.register_agent(agent_cls(config=self.config))

        if mode == "nexus":
            from aurora.agents.methodology.methodology_advisor import MethodologyAdvisor
            from aurora.agents.methodology.model_advisor import ModelAdvisor
            from aurora.agents.methodology.dataset_builder import DatasetBuilder
            from aurora.agents.advanced.policy_analyzer import PolicyAnalyzer
            from aurora.agents.advanced.peer_review_simulator import PeerReviewSimulator
            from aurora.agents.integrations.academic_api_agent import AcademicAPIAgent
            from aurora.agents.integrations.data_api_agent import DataAPIAgent
            from aurora.agents.knowledge.ontology_builder import OntologyBuilder
            from aurora.agents.knowledge.reasoning_engine import ReasoningEngine
            from aurora.agents.knowledge.knowledge_graph_agent import KnowledgeGraphAgent

            for agent_cls in (
                MethodologyAdvisor, ModelAdvisor, DatasetBuilder,
                PolicyAnalyzer, PeerReviewSimulator,
                AcademicAPIAgent, DataAPIAgent,
                OntologyBuilder, ReasoningEngine, KnowledgeGraphAgent,
            ):
                self.orchestrator.register_agent(agent_cls(config=self.config))

    # ── Task execution ────────────────────────────────────────────────────────

    def run_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Enqueue and immediately execute a single *task*.

        Args:
            task: Task dict with at minimum ``"type"`` and ``"query"`` keys.

        Returns:
            The execution result dictionary.
        """
        if not self._initialized:
            self.initialize()

        task_id = self.task_manager.add_task(task)
        queued = self.task_manager.get_next_task()
        if queued is None:
            return {"status": "error", "message": "Task queue returned no task."}

        task_type = queued.get("type", "generic")
        workflow = self._get_workflow(task_type)

        logger.info("Running task '%s' (id=%s) with workflow: %s", task_type, task_id, workflow)
        result_context = self.orchestrator.execute_workflow(workflow, context=queued)
        self.task_manager.mark_complete(task_id, result=result_context)
        return result_context

    def run_workflow(self, workflow: List[str], context: Dict[str, Any]) -> Dict[str, Any]:
        """Run an explicit agent workflow.

        Args:
            workflow: Ordered list of agent names.
            context:  Shared context / task payload.

        Returns:
            Final context dict.
        """
        if not self._initialized:
            self.initialize()
        return self.orchestrator.execute_workflow(workflow, context)

    # ── Status ────────────────────────────────────────────────────────────────

    def get_status(self) -> Dict[str, Any]:
        """Return a snapshot of the engine's current state.

        Returns:
            Dict with ``mode``, ``initialized``, ``active_agents``,
            ``pending_tasks``, and LLM stats.
        """
        return {
            "mode": self._mode,
            "initialized": self._initialized,
            "active_agents": self.orchestrator.get_active_agents(),
            "pending_tasks": self.task_manager.pending_count(),
            "llm_stats": self.llm_router.get_stats(),
        }

    # ── Private helpers ───────────────────────────────────────────────────────

    def _get_workflow(self, task_type: str) -> List[str]:
        """Map a task type to the default agent workflow."""
        workflows: Dict[str, List[str]] = {
            "literature_review": [
                "research_planner", "paper_analyzer",
                "knowledge_synthesizer", "gap_detector",
                "literature_writer", "citation_agent",
            ],
            "hypothesis_generation": [
                "paper_analyzer", "concept_mapper",
                "gap_detector", "hypothesis_generator",
            ],
            "generic": ["paper_analyzer", "knowledge_synthesizer"],
        }
        return workflows.get(task_type, workflows["generic"])

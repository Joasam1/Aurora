"""Agent Orchestrator – registers agents and coordinates multi-step workflows."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.core.agent_orchestrator")


class AgentOrchestrator:
    """Register agents and execute ordered agent workflows.

    A *workflow* is a list of agent names (strings).  The orchestrator looks
    up each agent in its registry and calls :meth:`~BaseAgent.run` in
    sequence, passing the accumulated *context* dictionary between steps.

    Example::

        orch = AgentOrchestrator()
        orch.register_agent(PaperAnalyzer())
        orch.register_agent(KnowledgeSynthesizer())

        result = orch.execute_workflow(
            workflow=["paper_analyzer", "knowledge_synthesizer"],
            context={"query": "climate change", "papers": [...]},
        )
    """

    def __init__(self) -> None:
        self._registry: Dict[str, BaseAgent] = {}

    # ── Registration ─────────────────────────────────────────────────────────

    def register_agent(self, agent: BaseAgent) -> None:
        """Add *agent* to the registry under its canonical name.

        Args:
            agent: An instance of a :class:`~aurora.agents.base_agent.BaseAgent`
                   subclass.
        """
        name = agent.get_name()
        if name in self._registry:
            logger.warning("Replacing already-registered agent '%s'.", name)
        self._registry[name] = agent
        logger.debug("Registered agent '%s'.", name)

    def unregister_agent(self, name: str) -> None:
        """Remove agent *name* from the registry."""
        self._registry.pop(name, None)

    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """Return the agent registered as *name*, or ``None``."""
        return self._registry.get(name)

    def get_active_agents(self) -> List[str]:
        """Return the names of all currently registered agents."""
        return list(self._registry.keys())

    # ── Workflow execution ───────────────────────────────────────────────────

    def execute_workflow(
        self,
        workflow: List[str],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Run *workflow* steps in order, threading results through *context*.

        Each agent receives the current *context* as its ``task`` dict and its
        output is merged back into *context* under the key ``"<agent_name>_result"``.

        Args:
            workflow: Ordered list of agent names to invoke.
            context:  Shared context dict (mutated in-place).

        Returns:
            The final context dict (includes all intermediate results).
        """
        logger.info("Starting workflow: %s", " → ".join(workflow))
        context.setdefault("workflow_trace", [])

        for step_name in workflow:
            agent = self._registry.get(step_name)
            if agent is None:
                logger.warning("Agent '%s' not registered – skipping step.", step_name)
                context["workflow_trace"].append({"step": step_name, "status": "skipped"})
                continue

            logger.info("Executing agent: %s", step_name)
            try:
                result = agent.run(context)
                context[f"{step_name}_result"] = result
                context["workflow_trace"].append({"step": step_name, "status": "success"})
                agent.log_result(result)
            except Exception as exc:  # noqa: BLE001
                logger.error("Agent '%s' raised an error: %s", step_name, exc)
                context[f"{step_name}_result"] = {"status": "error", "error": str(exc)}
                context["workflow_trace"].append({"step": step_name, "status": "error", "error": str(exc)})

        logger.info("Workflow complete. Steps executed: %d", len(workflow))
        return context

    def execute_parallel_workflow(
        self,
        agents: List[str],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Run agents concurrently using :mod:`concurrent.futures`.

        Note: agents must be thread-safe.

        Args:
            agents:  Agent names to run simultaneously.
            context: Shared read-only context (each agent receives a copy).

        Returns:
            Merged results dict.
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed
        import copy

        results: Dict[str, Any] = {}
        futures = {}

        with ThreadPoolExecutor(max_workers=len(agents)) as pool:
            for name in agents:
                agent = self._registry.get(name)
                if agent:
                    future = pool.submit(agent.run, copy.deepcopy(context))
                    futures[future] = name

            for future in as_completed(futures):
                name = futures[future]
                try:
                    results[f"{name}_result"] = future.result()
                except Exception as exc:  # noqa: BLE001
                    results[f"{name}_result"] = {"status": "error", "error": str(exc)}

        return {**context, **results}

"""Hypothesis Pipeline – end-to-end pipeline for generating research hypotheses."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.core.aurora_engine import AuroraEngine

logger = logging.getLogger("aurora.pipelines.hypothesis")


class HypothesisPipeline:
    """Orchestrate the hypothesis generation workflow.

    Usage::

        pipeline = HypothesisPipeline(mode="core")
        result = pipeline.run(query="determinants of economic growth", n_hypotheses=5)
    """

    DEFAULT_WORKFLOW = [
        "research_planner",
        "paper_analyzer",
        "concept_mapper",
        "knowledge_synthesizer",
        "gap_detector",
        "hypothesis_generator",
    ]

    def __init__(self, mode: str = "core", engine: Optional[AuroraEngine] = None) -> None:
        self.mode = mode
        self.engine = engine or AuroraEngine()
        if not self.engine._initialized:
            self.engine.initialize(mode=mode)

    def run(
        self,
        query: str,
        papers: Optional[List[Dict[str, Any]]] = None,
        n_hypotheses: int = 5,
    ) -> Dict[str, Any]:
        """Execute the hypothesis generation pipeline.

        Args:
            query:         Research topic or question.
            papers:        Pre-loaded paper dicts.
            n_hypotheses:  Number of hypotheses to generate.

        Returns:
            Pipeline result context dict including hypotheses.
        """
        context: Dict[str, Any] = {
            "query": query,
            "type": "hypothesis_generation",
            "papers": papers or [],
            "n_hypotheses": n_hypotheses,
        }
        logger.info("Starting hypothesis pipeline for query: %s", query)
        return self.engine.run_workflow(self.DEFAULT_WORKFLOW, context)

    def get_hypotheses(self, result_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract hypotheses from the result context.

        Args:
            result_context: Context dict returned by :meth:`run`.

        Returns:
            List of hypothesis dicts.
        """
        gen_result = result_context.get("hypothesis_generator_result", {})
        if isinstance(gen_result, dict):
            inner = gen_result.get("result", {})
            if isinstance(inner, dict):
                return inner.get("hypotheses", [])
        return []

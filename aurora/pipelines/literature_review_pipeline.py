"""Literature Review Pipeline – end-to-end pipeline for producing a literature review."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.core.aurora_engine import AuroraEngine

logger = logging.getLogger("aurora.pipelines.literature_review")


class LiteratureReviewPipeline:
    """Orchestrate a complete literature review from query to written report.

    Usage::

        pipeline = LiteratureReviewPipeline(mode="core")
        result = pipeline.run(query="impact of social media on mental health")
    """

    DEFAULT_WORKFLOW = [
        "research_planner",
        "paper_analyzer",
        "knowledge_synthesizer",
        "gap_detector",
        "literature_writer",
        "citation_agent",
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
        style: str = "apa",
        depth: str = "standard",
    ) -> Dict[str, Any]:
        """Execute the literature review pipeline.

        Args:
            query:  Research topic or question.
            papers: Pre-loaded list of paper dicts (optional).
            style:  Citation style.
            depth:  Research depth (``"brief"``, ``"standard"``, ``"deep"``).

        Returns:
            Pipeline result context dict.
        """
        context: Dict[str, Any] = {
            "query": query,
            "type": "literature_review",
            "papers": papers or [],
            "style": style,
            "depth": depth,
        }
        logger.info("Starting literature review pipeline for query: %s", query)
        return self.engine.run_workflow(self.DEFAULT_WORKFLOW, context)

    def run_extended(
        self,
        query: str,
        papers: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Extended workflow including trend detection and variable extraction."""
        extended_workflow = self.DEFAULT_WORKFLOW + ["trend_detector", "variable_extractor"]
        context: Dict[str, Any] = {
            "query": query,
            "type": "literature_review",
            "papers": papers or [],
        }
        return self.engine.run_workflow(extended_workflow, context)

"""Research Planner – decomposes a research topic into a structured plan."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class ResearchPlanner(BaseAgent):
    """Create a structured research plan with questions, phases, and milestones."""

    def get_name(self) -> str:
        return "research_planner"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a research plan for *task["query"]*.

        Expected keys:
            * ``"query"`` – high-level research topic or question.
            * ``"depth"`` – ``"brief"`` | ``"standard"`` | ``"deep"`` (default ``"standard"``).
        """
        self.validate_task(task, ["query"])
        query: str = task["query"]
        depth: str = task.get("depth", "standard")

        plan = self._build_plan(query, depth)
        result = self.format_output(content=plan, metadata={"depth": depth})
        self.log_result(result)
        return result

    def _build_plan(self, query: str, depth: str) -> Dict[str, Any]:
        phases = self._define_phases(depth)
        return {
            "topic": query,
            "research_questions": self._generate_rqs(query),
            "scope": self._define_scope(query),
            "phases": phases,
            "estimated_sources": {"brief": 10, "standard": 30, "deep": 80}.get(depth, 30),
            "suggested_keywords": self._extract_keywords(query),
        }

    def _generate_rqs(self, query: str) -> List[str]:
        return [
            f"What are the primary determinants of {query}?",
            f"How has {query} evolved over the past decade?",
            f"What methodological approaches are most effective for studying {query}?",
            f"What are the key gaps in the current understanding of {query}?",
        ]

    def _define_scope(self, query: str) -> Dict[str, Any]:
        return {
            "inclusion_criteria": [
                "Peer-reviewed articles published in the last 10 years",
                f"Studies directly addressing {query}",
                "English-language publications",
            ],
            "exclusion_criteria": [
                "Grey literature without peer review",
                "Studies with sample size < 50 (quantitative)",
                "Opinion pieces without empirical data",
            ],
        }

    def _define_phases(self, depth: str) -> List[Dict[str, str]]:
        base_phases = [
            {"phase": "1", "name": "Search & Collection", "description": "Identify and gather relevant literature."},
            {"phase": "2", "name": "Screening", "description": "Apply inclusion/exclusion criteria."},
            {"phase": "3", "name": "Analysis", "description": "Extract and analyse key information from papers."},
            {"phase": "4", "name": "Synthesis", "description": "Integrate findings into coherent themes."},
            {"phase": "5", "name": "Writing", "description": "Draft the literature review."},
        ]
        if depth == "deep":
            base_phases.append(
                {"phase": "6", "name": "Expert Validation", "description": "Validate synthesis with domain expert simulation."}
            )
        return base_phases

    def _extract_keywords(self, query: str) -> List[str]:
        stop_words = {"the", "a", "an", "of", "in", "and", "or", "to", "for", "on", "with"}
        words = [w.lower().strip(".,?!") for w in query.split() if w.lower() not in stop_words]
        return words[:8]

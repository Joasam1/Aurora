"""Hypothesis Generator – produces testable hypotheses from gaps and synthesis."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class HypothesisGenerator(BaseAgent):
    """Generate novel, testable research hypotheses from detected gaps."""

    def get_name(self) -> str:
        return "hypothesis_generator"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Generate hypotheses.

        Expected keys:
            * ``"gap_detector_result"`` – gap analysis output.
            * ``"query"`` – research topic.
            * ``"n_hypotheses"`` – number to generate (default 5).
        """
        gaps_envelope = task.get("gap_detector_result", {})
        gaps: Dict[str, Any] = {}
        if isinstance(gaps_envelope, dict):
            gaps = gaps_envelope.get("result", {})

        query = task.get("query", gaps.get("topic", ""))
        n = int(task.get("n_hypotheses", 5))
        themes: List[str] = task.get("themes", [])

        hypotheses = self._generate(query, gaps, themes, n)
        result = self.format_output(content={"hypotheses": hypotheses})
        self.log_result(result)
        return result

    def _generate(
        self,
        query: str,
        gaps: Dict[str, Any],
        themes: List[str],
        n: int,
    ) -> List[Dict[str, Any]]:
        priority_gaps = gaps.get("priority_gaps", [])
        conceptual_gaps = gaps.get("conceptual_gaps", [])

        hypotheses: List[Dict[str, Any]] = []

        # Generate from priority gaps
        for i, gap in enumerate(priority_gaps[:n]):
            hypotheses.append(self._hypothesis_from_gap(gap, query, i + 1))

        # Fill up from themes
        for i, theme in enumerate(themes):
            if len(hypotheses) >= n:
                break
            hypotheses.append({
                "id": len(hypotheses) + 1,
                "statement": f"There is a significant relationship between {theme} and outcomes in {query}.",
                "type": "associative",
                "testability": "high",
                "suggested_design": "Correlational or regression analysis",
                "source": "theme",
            })

        # Generic fallback
        if not hypotheses:
            hypotheses.append({
                "id": 1,
                "statement": f"Contextual factors moderate the primary effects observed in {query} research.",
                "type": "moderating",
                "testability": "medium",
                "suggested_design": "Moderation analysis with interaction terms",
                "source": "fallback",
            })

        return hypotheses[:n]

    def _hypothesis_from_gap(self, gap: str, query: str, idx: int) -> Dict[str, Any]:
        return {
            "id": idx,
            "statement": f"Addressing the gap – '{gap[:80]}' – will yield novel insights into {query}.",
            "null_hypothesis": f"There is no significant effect related to: {gap[:60]}.",
            "type": "directional",
            "testability": "medium",
            "suggested_design": "Systematic review or empirical study with appropriate controls",
            "source": "gap_analysis",
        }

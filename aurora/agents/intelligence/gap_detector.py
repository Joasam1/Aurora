"""Gap Detector – identifies research gaps in a body of literature."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class GapDetector(BaseAgent):
    """Detect unexplored research questions and methodological gaps."""

    def get_name(self) -> str:
        return "gap_detector"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Identify research gaps from synthesised knowledge.

        Expected keys:
            * ``"knowledge_synthesizer_result"`` – synthesis output.
            * ``"query"`` – research topic.
        """
        synthesis_envelope = task.get("knowledge_synthesizer_result", {})
        synthesis: Dict[str, Any] = {}
        if isinstance(synthesis_envelope, dict):
            synthesis = synthesis_envelope.get("result", {})

        query = task.get("query", synthesis.get("topic", ""))
        gaps = self._detect_gaps(query, synthesis)

        result = self.format_output(content=gaps)
        self.log_result(result)
        return result

    def _detect_gaps(self, query: str, synthesis: Dict[str, Any]) -> Dict[str, Any]:
        themes = synthesis.get("dominant_themes", [])
        consensus = synthesis.get("consensus_level", "unknown")
        findings = synthesis.get("common_findings", [])

        conceptual_gaps = self._find_conceptual_gaps(query, themes)
        methodological_gaps = self._find_methodological_gaps(synthesis)
        empirical_gaps = self._find_empirical_gaps(findings)

        return {
            "topic": query,
            "conceptual_gaps": conceptual_gaps,
            "methodological_gaps": methodological_gaps,
            "empirical_gaps": empirical_gaps,
            "priority_gaps": (conceptual_gaps + methodological_gaps)[:3],
            "consensus_level": consensus,
            "gap_severity": self._score_severity(conceptual_gaps, methodological_gaps, empirical_gaps),
        }

    def _find_conceptual_gaps(self, query: str, themes: List[str]) -> List[str]:
        gaps = [
            f"Limited theoretical frameworks for understanding {query} in non-Western contexts.",
            f"Insufficient longitudinal studies tracking {query} over time.",
            f"Lack of cross-disciplinary integration between {themes[0] if themes else 'key concepts'} and adjacent fields.",
        ]
        return gaps

    def _find_methodological_gaps(self, synthesis: Dict[str, Any]) -> List[str]:
        methods = synthesis.get("methodological_approaches", [])
        if len(methods) < 2:
            return [
                "Over-reliance on a single methodological paradigm.",
                "Absence of mixed-methods approaches combining quantitative and qualitative evidence.",
            ]
        return [
            "Need for more robust causal identification strategies (e.g. quasi-experimental designs).",
            "Limited replication studies to verify existing findings.",
        ]

    def _find_empirical_gaps(self, findings: List[str]) -> List[str]:
        if not findings:
            return ["Insufficient empirical evidence to draw firm conclusions."]
        return [
            "Under-represented populations in existing studies.",
            "Limited data from low-income and middle-income country contexts.",
            "Short follow-up periods obscuring long-term effects.",
        ]

    def _score_severity(
        self,
        conceptual: List[str],
        methodological: List[str],
        empirical: List[str],
    ) -> str:
        total = len(conceptual) + len(methodological) + len(empirical)
        if total >= 8:
            return "high"
        if total >= 4:
            return "medium"
        return "low"

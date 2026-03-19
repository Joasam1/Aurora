"""Reasoning Engine – applies logical inference over extracted knowledge."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class ReasoningEngine(BaseAgent):
    """Apply structured reasoning to derive new insights from existing knowledge."""

    def get_name(self) -> str:
        return "reasoning_engine"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Perform reasoning over knowledge artefacts.

        Expected keys:
            * ``"knowledge_synthesizer_result"`` – synthesis.
            * ``"gap_detector_result"``          – gaps.
            * ``"query"``                        – research question.
            * ``"reasoning_mode"``               – ``"deductive"`` | ``"inductive"`` | ``"abductive"`` (default ``"abductive"``).
        """
        query: str = task.get("query", "")
        mode: str = task.get("reasoning_mode", "abductive")

        synthesis: Dict[str, Any] = task.get("knowledge_synthesizer_result", {}).get("result", {}) \
            if isinstance(task.get("knowledge_synthesizer_result"), dict) else {}
        gaps: Dict[str, Any] = task.get("gap_detector_result", {}).get("result", {}) \
            if isinstance(task.get("gap_detector_result"), dict) else {}

        inferences = self._reason(query, synthesis, gaps, mode)
        result = self.format_output(content=inferences, metadata={"mode": mode})
        self.log_result(result)
        return result

    def _reason(
        self,
        query: str,
        synthesis: Dict[str, Any],
        gaps: Dict[str, Any],
        mode: str,
    ) -> Dict[str, Any]:
        findings = synthesis.get("common_findings", [])
        themes = synthesis.get("dominant_themes", [])
        priority_gaps = gaps.get("priority_gaps", [])

        if mode == "deductive":
            inferences = self._deductive(query, findings, themes)
        elif mode == "inductive":
            inferences = self._inductive(query, findings)
        else:
            inferences = self._abductive(query, findings, priority_gaps)

        return {
            "query": query,
            "reasoning_mode": mode,
            "premises": findings[:3],
            "inferences": inferences,
            "confidence": self._confidence(inferences, findings),
        }

    def _deductive(self, query: str, findings: List[str], themes: List[str]) -> List[str]:
        return [
            f"Given that {findings[0][:80] if findings else 'evidence exists'}, it follows that {query} is influenced by {themes[0] if themes else 'key factors'}.",
            "All studies conforming to the established theoretical framework support this conclusion.",
            "Therefore, interventions targeting identified mechanisms should yield predictable outcomes.",
        ]

    def _inductive(self, query: str, findings: List[str]) -> List[str]:
        return [
            f"Across {len(findings)} observed findings, a consistent pattern emerges for {query}.",
            "The recurrence of similar results across diverse contexts supports generalisation.",
            "A broader theory may be induced from the accumulation of case-level evidence.",
        ]

    def _abductive(self, query: str, findings: List[str], gaps: List[str]) -> List[str]:
        return [
            f"The most plausible explanation for the observed patterns in {query} involves multiple interacting mechanisms.",
            f"Given the gaps ({gaps[0][:60] if gaps else 'unresolved questions'}), the best current hypothesis involves context-specific moderators.",
            "Further evidence is required to adjudicate between competing explanations.",
        ]

    def _confidence(self, inferences: List[str], findings: List[str]) -> str:
        if len(findings) >= 5 and len(inferences) >= 3:
            return "moderate"
        if len(findings) < 2:
            return "low"
        return "moderate"

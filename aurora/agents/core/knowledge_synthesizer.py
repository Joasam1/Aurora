"""Knowledge Synthesizer – combines insights across multiple papers."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class KnowledgeSynthesizer(BaseAgent):
    """Synthesise knowledge from analysed papers into a coherent narrative."""

    def get_name(self) -> str:
        return "knowledge_synthesizer"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Synthesise knowledge from paper analyses.

        Expected keys in *task*:
            * ``"paper_analyzer_result"`` – output from :class:`PaperAnalyzer`.
            * ``"query"`` – the research question / topic.
        """
        analyses_envelope = task.get("paper_analyzer_result", {})
        analyses: List[Dict[str, Any]] = []
        if isinstance(analyses_envelope, dict):
            analyses = analyses_envelope.get("result", {}).get("analyses", [])

        query = task.get("query", "")
        synthesis = self._synthesise(query, analyses)
        result = self.format_output(
            content=synthesis,
            metadata={"source_count": len(analyses)},
        )
        self.log_result(result)
        return result

    def _synthesise(self, query: str, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        all_findings: List[str] = []
        all_methods: List[str] = []
        themes: Dict[str, int] = {}

        for a in analyses:
            all_findings.extend(a.get("key_findings", []))
            method = a.get("methodology", "")
            if method and method != "Methodology not explicitly identified.":
                all_methods.append(method[:100])
            for finding in a.get("key_findings", []):
                words = finding.lower().split()
                for word in words:
                    if len(word) > 5:
                        themes[word] = themes.get(word, 0) + 1

        top_themes = sorted(themes, key=themes.get, reverse=True)[:10]  # type: ignore[arg-type]

        return {
            "topic": query,
            "summary": (
                f"Synthesis of {len(analyses)} papers on '{query}'. "
                f"Key themes: {', '.join(top_themes)}."
            ),
            "common_findings": all_findings[:8],
            "methodological_approaches": list(set(all_methods))[:5],
            "dominant_themes": top_themes,
            "consensus_level": self._assess_consensus(all_findings),
        }

    def _assess_consensus(self, findings: List[str]) -> str:
        if len(findings) < 3:
            return "insufficient_data"
        # Crude heuristic: check for contradictory language
        contradictions = sum(
            1 for f in findings
            if any(w in f.lower() for w in ("however", "contrary", "disagree", "inconsistent"))
        )
        if contradictions / max(len(findings), 1) > 0.3:
            return "contested"
        return "moderate_consensus"

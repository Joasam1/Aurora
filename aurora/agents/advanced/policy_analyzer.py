"""Policy Analyzer – evaluates policy implications of research findings."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class PolicyAnalyzer(BaseAgent):
    """Analyse policy implications from research synthesis."""

    def get_name(self) -> str:
        return "policy_analyzer"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Generate policy analysis.

        Expected keys:
            * ``"query"`` – research/policy topic.
            * ``"knowledge_synthesizer_result"`` – synthesis.
            * ``"stakeholders"`` – optional list of target stakeholder groups.
        """
        query: str = task.get("query", "")
        synthesis_envelope = task.get("knowledge_synthesizer_result", {})
        synthesis: Dict[str, Any] = {}
        if isinstance(synthesis_envelope, dict):
            synthesis = synthesis_envelope.get("result", {})

        stakeholders: List[str] = task.get("stakeholders", [
            "government agencies",
            "NGOs and civil society",
            "private sector",
            "academic institutions",
        ])

        analysis = self._analyse(query, synthesis, stakeholders)
        result = self.format_output(content=analysis)
        self.log_result(result)
        return result

    def _analyse(
        self,
        query: str,
        synthesis: Dict[str, Any],
        stakeholders: List[str],
    ) -> Dict[str, Any]:
        findings = synthesis.get("common_findings", [])
        themes = synthesis.get("dominant_themes", [])

        return {
            "topic": query,
            "policy_relevance": self._assess_relevance(query, themes),
            "key_policy_implications": self._derive_implications(findings, themes),
            "stakeholder_mapping": {s: self._stakeholder_implications(s, themes) for s in stakeholders},
            "recommendations": self._generate_recommendations(query, findings),
            "implementation_barriers": [
                "Resource and budget constraints.",
                "Institutional resistance to change.",
                "Data availability and monitoring challenges.",
                "Political economy and vested interests.",
            ],
            "evidence_strength": synthesis.get("consensus_level", "unknown"),
        }

    def _assess_relevance(self, query: str, themes: List[str]) -> str:
        policy_terms = {"policy", "governance", "regulation", "intervention", "programme", "government"}
        if any(t in policy_terms for t in themes):
            return "high"
        if any(t in query.lower() for t in policy_terms):
            return "high"
        return "moderate"

    def _derive_implications(self, findings: List[str], themes: List[str]) -> List[str]:
        implications = [f"Evidence suggests: {f[:100]}." for f in findings[:3]]
        if themes:
            implications.append(f"Policy attention should focus on: {', '.join(themes[:3])}.")
        if not implications:
            implications = ["Further empirical evidence is needed before firm policy recommendations can be made."]
        return implications

    def _stakeholder_implications(self, stakeholder: str, themes: List[str]) -> str:
        theme_str = ", ".join(themes[:3]) if themes else "relevant areas"
        return (
            f"{stakeholder.capitalize()} should align strategies with evidence on {theme_str}, "
            "invest in capacity building, and foster cross-sector collaboration."
        )

    def _generate_recommendations(self, query: str, findings: List[str]) -> List[str]:
        return [
            f"Commission further research to deepen understanding of {query}.",
            "Establish multi-stakeholder task forces to translate findings into actionable policies.",
            "Develop monitoring and evaluation frameworks tied to the identified outcomes.",
            "Pilot interventions in low-risk contexts before scaling.",
        ]

"""Methodology Advisor – recommends research designs and methods."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class MethodologyAdvisor(BaseAgent):
    """Recommend appropriate research methodologies based on the query and gaps."""

    def get_name(self) -> str:
        return "methodology_advisor"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Recommend methodologies.

        Expected keys:
            * ``"query"`` – research topic/question.
            * ``"gap_detector_result"`` – gap analysis output.
            * ``"research_type"`` – ``"quantitative"``, ``"qualitative"``, or
              ``"mixed"`` (optional, auto-detected if absent).
        """
        query: str = task.get("query", "")
        gaps_envelope = task.get("gap_detector_result", {})
        gaps: Dict[str, Any] = {}
        if isinstance(gaps_envelope, dict):
            gaps = gaps_envelope.get("result", {})

        research_type: str = task.get("research_type", self._infer_type(query, gaps))
        recommendations = self._recommend(query, gaps, research_type)

        result = self.format_output(
            content=recommendations,
            metadata={"inferred_type": research_type},
        )
        self.log_result(result)
        return result

    def _infer_type(self, query: str, gaps: Dict[str, Any]) -> str:
        quantitative_kw = {"measure", "effect", "predict", "estimate", "causal", "regression", "survey"}
        qualitative_kw = {"experience", "perception", "meaning", "narrative", "interpret", "explore"}
        q_lower = query.lower()
        if any(kw in q_lower for kw in quantitative_kw):
            return "quantitative"
        if any(kw in q_lower for kw in qualitative_kw):
            return "qualitative"
        return "mixed"

    def _recommend(
        self, query: str, gaps: Dict[str, Any], research_type: str
    ) -> Dict[str, Any]:
        designs = {
            "quantitative": [
                "Randomised Controlled Trial (RCT)",
                "Quasi-experimental design (difference-in-differences, regression discontinuity)",
                "Cross-sectional survey with multivariate regression",
                "Panel data analysis with fixed/random effects",
            ],
            "qualitative": [
                "Grounded theory",
                "Phenomenological study",
                "Ethnographic case study",
                "Thematic analysis of interviews/documents",
            ],
            "mixed": [
                "Exploratory sequential mixed methods",
                "Explanatory sequential mixed methods",
                "Convergent parallel design",
            ],
        }

        return {
            "query": query,
            "recommended_type": research_type,
            "designs": designs.get(research_type, designs["mixed"]),
            "data_collection_methods": self._data_methods(research_type),
            "analysis_approaches": self._analysis_approaches(research_type),
            "validity_considerations": self._validity(research_type),
            "ethical_considerations": [
                "Obtain informed consent from participants.",
                "Ensure data anonymisation where applicable.",
                "Register study protocol before data collection.",
            ],
        }

    def _data_methods(self, research_type: str) -> List[str]:
        methods = {
            "quantitative": ["Structured surveys", "Administrative datasets", "Experiments", "Sensor data"],
            "qualitative": ["Semi-structured interviews", "Focus groups", "Document analysis", "Observation"],
            "mixed": ["Surveys with open-ended questions", "Sequential interview follow-up", "Mixed data triangulation"],
        }
        return methods.get(research_type, [])

    def _analysis_approaches(self, research_type: str) -> List[str]:
        approaches = {
            "quantitative": ["OLS regression", "Logistic regression", "Structural equation modelling (SEM)", "Meta-analysis"],
            "qualitative": ["Thematic analysis", "Content analysis", "Discourse analysis", "Grounded theory coding"],
            "mixed": ["Convergent analysis", "Integration through joint display", "Narrative weaving"],
        }
        return approaches.get(research_type, [])

    def _validity(self, research_type: str) -> List[str]:
        if research_type == "quantitative":
            return ["Internal validity", "External validity", "Measurement validity (construct, criterion)"]
        if research_type == "qualitative":
            return ["Credibility", "Transferability", "Dependability", "Confirmability"]
        return ["Mixed-method integration quality", "Inference quality", "Strand validity"]

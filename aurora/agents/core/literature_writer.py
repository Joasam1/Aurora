"""Literature Writer – drafts structured literature review sections."""
from __future__ import annotations

from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class LiteratureWriter(BaseAgent):
    """Generate a structured literature review from synthesised knowledge."""

    def get_name(self) -> str:
        return "literature_writer"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Write a literature review.

        Expected keys in *task*:
            * ``"knowledge_synthesizer_result"`` – synthesis output.
            * ``"query"`` – research topic.
            * ``"style"`` – ``"apa"`` | ``"mla"`` | ``"chicago"`` (default ``"apa"``).
        """
        synthesis_envelope = task.get("knowledge_synthesizer_result", {})
        synthesis: Dict[str, Any] = {}
        if isinstance(synthesis_envelope, dict):
            synthesis = synthesis_envelope.get("result", {})

        query = task.get("query", synthesis.get("topic", ""))
        style = task.get("style", "apa")

        review = self._draft_review(query, synthesis, style)
        result = self.format_output(content=review, metadata={"style": style})
        self.log_result(result)
        return result

    def _draft_review(
        self, query: str, synthesis: Dict[str, Any], style: str
    ) -> Dict[str, str]:
        themes = synthesis.get("dominant_themes", [])
        findings = synthesis.get("common_findings", [])
        methods = synthesis.get("methodological_approaches", [])
        consensus = synthesis.get("consensus_level", "unknown")

        intro = (
            f"This literature review examines research on '{query}'. "
            f"The analysis covers {synthesis.get('source_count', 'multiple')} studies "
            f"and identifies dominant themes including: {', '.join(themes[:5]) or 'various concepts'}."
        )

        body_paragraphs: List[str] = []
        if findings:
            body_paragraphs.append(
                "Several studies converge on key findings. "
                + " ".join(f[:120] + "." for f in findings[:4] if f)
            )
        if methods:
            body_paragraphs.append(
                "Methodologically, the literature employs diverse approaches including: "
                + "; ".join(methods[:3]) + "."
            )

        conclusion = (
            f"The overall consensus in the literature is characterised as '{consensus}'. "
            "Future research should address identified gaps and inconsistencies."
        )

        return {
            "introduction": intro,
            "body": "\n\n".join(body_paragraphs) or "No findings extracted from source material.",
            "conclusion": conclusion,
            "full_text": f"{intro}\n\n" + "\n\n".join(body_paragraphs) + f"\n\n{conclusion}",
        }

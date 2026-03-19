"""Paper Analyzer – extracts key information from research papers."""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.paper_analyzer")


class PaperAnalyzer(BaseAgent):
    """Analyse individual research papers to extract structured information.

    For each paper in the task's ``"papers"`` list (or the raw ``"text"``),
    the agent extracts:

    * Title, authors, year, abstract
    * Research questions / objectives
    * Methodology summary
    * Key findings
    * Limitations
    """

    def get_name(self) -> str:
        return "paper_analyzer"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse papers from *task*.

        Expected task keys:
            * ``"papers"``  – list of dicts with at least a ``"text"`` field.
            * OR ``"text"`` – raw paper text.

        Returns:
            Envelope with ``"analyses"`` list.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        if not papers and "text" in task:
            papers = [{"text": task["text"], "title": task.get("title", "Unknown")}]

        analyses = [self._analyse_paper(p) for p in papers]
        result = self.format_output(
            content={"analyses": analyses, "count": len(analyses)},
            metadata={"query": task.get("query", "")},
        )
        self.log_result(result)
        return result

    def _analyse_paper(self, paper: Dict[str, Any]) -> Dict[str, Any]:
        text = paper.get("text", "")
        title = paper.get("title", "Untitled")
        return {
            "title": title,
            "authors": paper.get("authors", []),
            "year": paper.get("year"),
            "abstract": self._extract_abstract(text),
            "research_questions": self._extract_research_questions(text),
            "methodology": self._extract_methodology(text),
            "key_findings": self._extract_findings(text),
            "limitations": self._extract_limitations(text),
            "word_count": len(text.split()),
        }

    # ── Extraction helpers (placeholder NLP logic) ────────────────────────────

    def _extract_abstract(self, text: str) -> str:
        lower = text.lower()
        start = lower.find("abstract")
        if start != -1:
            segment = text[start + 8: start + 800].strip()
            return segment.split("\n\n")[0]
        return text[:300] + "..." if len(text) > 300 else text

    def _extract_research_questions(self, text: str) -> List[str]:
        questions: List[str] = []
        for sentence in text.split("."):
            s = sentence.strip()
            if any(kw in s.lower() for kw in ("this study", "we investigate", "we examine", "research question")):
                questions.append(s)
        return questions[:5]

    def _extract_methodology(self, text: str) -> str:
        lower = text.lower()
        for marker in ("methodology", "method", "approach", "we use", "we apply"):
            idx = lower.find(marker)
            if idx != -1:
                return text[idx: idx + 400].split("\n\n")[0].strip()
        return "Methodology not explicitly identified."

    def _extract_findings(self, text: str) -> List[str]:
        findings: List[str] = []
        for sentence in text.split("."):
            s = sentence.strip()
            if any(kw in s.lower() for kw in ("we find", "results show", "findings suggest", "we demonstrate")):
                findings.append(s)
        return findings[:5]

    def _extract_limitations(self, text: str) -> List[str]:
        limitations: List[str] = []
        lower = text.lower()
        idx = lower.find("limitation")
        if idx != -1:
            segment = text[idx: idx + 600]
            for sentence in segment.split("."):
                s = sentence.strip()
                if s:
                    limitations.append(s)
        return limitations[:3]

"""Citation Agent – formats and validates bibliographic references."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent


class CitationAgent(BaseAgent):
    """Format and validate citations in APA, MLA, or Chicago style."""

    STYLES = ("apa", "mla", "chicago")

    def get_name(self) -> str:
        return "citation_agent"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Format citations from the task's paper list.

        Expected keys in *task*:
            * ``"papers"`` – list of paper metadata dicts.
            * ``"style"``  – citation style (default ``"apa"``).
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        style: str = task.get("style", "apa").lower()
        if style not in self.STYLES:
            style = "apa"

        citations = [self._format_citation(p, style) for p in papers]
        result = self.format_output(
            content={"citations": citations, "style": style, "count": len(citations)},
        )
        self.log_result(result)
        return result

    def _format_citation(self, paper: Dict[str, Any], style: str) -> str:
        authors = paper.get("authors", ["Unknown Author"])
        title = paper.get("title", "Untitled")
        year = paper.get("year", "n.d.")
        journal = paper.get("journal", "")
        volume = paper.get("volume", "")
        issue = paper.get("issue", "")
        pages = paper.get("pages", "")
        doi = paper.get("doi", "")

        if style == "apa":
            return self._apa(authors, title, year, journal, volume, issue, pages, doi)
        if style == "mla":
            return self._mla(authors, title, year, journal, volume, issue, pages)
        return self._chicago(authors, title, year, journal, volume, issue, pages, doi)

    # ── Style formatters ─────────────────────────────────────────────────────

    def _apa(
        self,
        authors: List[str],
        title: str,
        year: Any,
        journal: str,
        volume: str,
        issue: str,
        pages: str,
        doi: str,
    ) -> str:
        author_str = self._format_authors_apa(authors)
        citation = f"{author_str} ({year}). {title}."
        if journal:
            citation += f" *{journal}*"
            if volume:
                citation += f", *{volume}*"
            if issue:
                citation += f"({issue})"
            if pages:
                citation += f", {pages}"
            citation += "."
        if doi:
            citation += f" https://doi.org/{doi}"
        return citation

    def _mla(
        self,
        authors: List[str],
        title: str,
        year: Any,
        journal: str,
        volume: str,
        issue: str,
        pages: str,
    ) -> str:
        author_str = authors[0] if authors else "Unknown"
        citation = f'{author_str}. "{title}."'
        if journal:
            citation += f" *{journal}*"
            if volume:
                citation += f", vol. {volume}"
            if issue:
                citation += f", no. {issue}"
            citation += f", {year}"
            if pages:
                citation += f", pp. {pages}"
        citation += "."
        return citation

    def _chicago(
        self,
        authors: List[str],
        title: str,
        year: Any,
        journal: str,
        volume: str,
        issue: str,
        pages: str,
        doi: str,
    ) -> str:
        author_str = authors[0] if authors else "Unknown"
        citation = f'{author_str}. "{title}."'
        if journal:
            citation += f" *{journal}*"
            if volume:
                citation += f" {volume}"
            if issue:
                citation += f", no. {issue}"
            citation += f" ({year})"
            if pages:
                citation += f": {pages}"
        citation += "."
        if doi:
            citation += f" https://doi.org/{doi}."
        return citation

    def _format_authors_apa(self, authors: List[str]) -> str:
        if not authors:
            return "Unknown Author"
        formatted = []
        for a in authors[:6]:
            parts = a.split()
            if len(parts) >= 2:
                last = parts[-1]
                initials = ". ".join(p[0].upper() for p in parts[:-1]) + "."
                formatted.append(f"{last}, {initials}")
            else:
                formatted.append(a)
        if len(authors) > 6:
            formatted.append("... et al.")
        return ", ".join(formatted[:-1]) + (f", & {formatted[-1]}" if len(formatted) > 1 else formatted[0])

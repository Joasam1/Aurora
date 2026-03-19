"""Citation Formatter – formats bibliographic citations in multiple styles."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


class CitationFormatter:
    """Format paper metadata into standard citation strings."""

    STYLES = ("apa", "mla", "chicago", "harvard", "ieee")

    def format(self, paper: Dict[str, Any], style: str = "apa") -> str:
        """Format *paper* metadata as a citation string in *style*.

        Args:
            paper: Dict with keys: ``authors``, ``title``, ``year``,
                   ``journal``, ``volume``, ``issue``, ``pages``, ``doi``.
            style: Citation style name (default ``"apa"``).

        Returns:
            Formatted citation string.
        """
        style = style.lower()
        formatters = {
            "apa": self._apa,
            "mla": self._mla,
            "chicago": self._chicago,
            "harvard": self._harvard,
            "ieee": self._ieee,
        }
        formatter = formatters.get(style, self._apa)
        return formatter(paper)

    def format_many(self, papers: List[Dict[str, Any]], style: str = "apa") -> List[str]:
        """Format a list of papers.

        Args:
            papers: List of paper metadata dicts.
            style:  Citation style.

        Returns:
            List of formatted citation strings.
        """
        return [self.format(p, style) for p in papers]

    # ── Style implementations ─────────────────────────────────────────────────

    def _apa(self, p: Dict[str, Any]) -> str:
        authors = self._apa_authors(p.get("authors", []))
        year = p.get("year", "n.d.")
        title = p.get("title", "Untitled")
        journal = p.get("journal", "")
        vol = p.get("volume", "")
        issue = p.get("issue", "")
        pages = p.get("pages", "")
        doi = p.get("doi", "")

        citation = f"{authors} ({year}). {title}."
        if journal:
            citation += f" *{journal}*"
            if vol:
                citation += f", *{vol}*"
            if issue:
                citation += f"({issue})"
            if pages:
                citation += f", {pages}"
            citation += "."
        if doi:
            citation += f" https://doi.org/{doi}"
        return citation

    def _mla(self, p: Dict[str, Any]) -> str:
        authors = p.get("authors", ["Unknown"])
        author_str = authors[0] if authors else "Unknown"
        title = p.get("title", "Untitled")
        journal = p.get("journal", "")
        vol = p.get("volume", "")
        issue = p.get("issue", "")
        year = p.get("year", "n.d.")
        pages = p.get("pages", "")
        citation = f'{author_str}. "{title}."'
        if journal:
            citation += f" *{journal}*"
            if vol:
                citation += f", vol. {vol}"
            if issue:
                citation += f", no. {issue}"
            citation += f", {year}"
            if pages:
                citation += f", pp. {pages}"
        citation += "."
        return citation

    def _chicago(self, p: Dict[str, Any]) -> str:
        authors = p.get("authors", ["Unknown"])
        author_str = authors[0] if authors else "Unknown"
        title = p.get("title", "Untitled")
        journal = p.get("journal", "")
        vol = p.get("volume", "")
        issue = p.get("issue", "")
        year = p.get("year", "n.d.")
        pages = p.get("pages", "")
        doi = p.get("doi", "")
        citation = f'{author_str}. "{title}."'
        if journal:
            citation += f" *{journal}* {vol}" if vol else f" *{journal}*"
            if issue:
                citation += f", no. {issue}"
            citation += f" ({year})"
            if pages:
                citation += f": {pages}"
        citation += "."
        if doi:
            citation += f" https://doi.org/{doi}."
        return citation

    def _harvard(self, p: Dict[str, Any]) -> str:
        authors = p.get("authors", ["Unknown"])
        author_str = ", ".join(authors[:3])
        if len(authors) > 3:
            author_str += " et al."
        year = p.get("year", "n.d.")
        title = p.get("title", "Untitled")
        journal = p.get("journal", "")
        vol = p.get("volume", "")
        issue = p.get("issue", "")
        pages = p.get("pages", "")
        citation = f"{author_str} ({year}) '{title}'"
        if journal:
            citation += f", *{journal}*"
            if vol:
                citation += f", {vol}"
            if issue:
                citation += f"({issue})"
            if pages:
                citation += f", pp. {pages}"
        citation += "."
        return citation

    def _ieee(self, p: Dict[str, Any]) -> str:
        authors = p.get("authors", ["Unknown"])
        initials_authors = [self._ieee_author(a) for a in authors[:6]]
        if len(authors) > 6:
            initials_authors.append("et al.")
        author_str = ", ".join(initials_authors)
        title = p.get("title", "Untitled")
        journal = p.get("journal", "")
        vol = p.get("volume", "")
        issue = p.get("issue", "")
        year = p.get("year", "n.d.")
        pages = p.get("pages", "")
        citation = f'{author_str}, "{title},"'
        if journal:
            citation += f" *{journal}*"
            if vol:
                citation += f", vol. {vol}"
            if issue:
                citation += f", no. {issue}"
            if pages:
                citation += f", pp. {pages}"
        citation += f", {year}."
        return citation

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _apa_authors(self, authors: List[str]) -> str:
        if not authors:
            return "Unknown Author"
        formatted = []
        for a in authors[:6]:
            parts = a.split()
            if len(parts) >= 2:
                last = parts[-1]
                initials = ". ".join(w[0].upper() for w in parts[:-1]) + "."
                formatted.append(f"{last}, {initials}")
            else:
                formatted.append(a)
        if len(authors) > 6:
            formatted.append("et al.")
        if len(formatted) == 1:
            return formatted[0]
        return ", ".join(formatted[:-1]) + f", & {formatted[-1]}"

    def _ieee_author(self, name: str) -> str:
        parts = name.split()
        if len(parts) >= 2:
            initials = " ".join(w[0].upper() + "." for w in parts[:-1])
            return f"{initials} {parts[-1]}"
        return name

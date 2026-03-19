"""Literature Discovery – searches for relevant papers across sources."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.literature_discovery")


class LiteratureDiscovery(BaseAgent):
    """Discover relevant literature using keyword and semantic search."""

    def get_name(self) -> str:
        return "literature_discovery"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Discover papers for the task's query.

        Expected keys:
            * ``"query"`` – search string.
            * ``"max_results"`` – cap (default 20).
            * ``"sources"`` – list of sources to query.
        """
        self.validate_task(task, ["query"])
        query: str = task["query"]
        max_results: int = int(task.get("max_results", 20))
        sources: List[str] = task.get("sources", ["semantic_scholar"])

        discovered: List[Dict[str, Any]] = []
        for source in sources:
            results = self._search_source(source, query, max_results)
            discovered.extend(results)

        # Deduplicate by DOI
        seen_dois: set = set()
        unique: List[Dict[str, Any]] = []
        for paper in discovered:
            doi = paper.get("doi")
            if doi and doi in seen_dois:
                continue
            if doi:
                seen_dois.add(doi)
            unique.append(paper)

        result = self.format_output(
            content={"papers": unique[: max_results], "total_found": len(unique)},
            metadata={"sources": sources, "query": query},
        )
        self.log_result(result)
        return result

    def _search_source(self, source: str, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Dispatch to the appropriate search backend."""
        if source == "semantic_scholar":
            return self._search_semantic_scholar(query, max_results)
        if source == "crossref":
            return self._search_crossref(query, max_results)
        logger.warning("Unknown source '%s' – returning empty.", source)
        return []

    def _search_semantic_scholar(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            import requests

            url = "https://api.semanticscholar.org/graph/v1/paper/search"
            params = {
                "query": query,
                "limit": min(max_results, 100),
                "fields": "title,authors,year,abstract,externalIds",
            }
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json().get("data", [])
            return [self._normalise_ss(p) for p in data]
        except Exception as exc:  # noqa: BLE001
            logger.error("Semantic Scholar search failed: %s", exc)
            return []

    def _search_crossref(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            import requests

            url = "https://api.crossref.org/works"
            params = {"query": query, "rows": min(max_results, 100)}
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            items = resp.json().get("message", {}).get("items", [])
            return [self._normalise_crossref(i) for i in items]
        except Exception as exc:  # noqa: BLE001
            logger.error("Crossref search failed: %s", exc)
            return []

    @staticmethod
    def _normalise_ss(raw: Dict[str, Any]) -> Dict[str, Any]:
        authors = [a.get("name", "") for a in raw.get("authors", [])]
        return {
            "title": raw.get("title", ""),
            "authors": authors,
            "year": raw.get("year"),
            "abstract": raw.get("abstract", ""),
            "doi": raw.get("externalIds", {}).get("DOI"),
            "source": "semantic_scholar",
        }

    @staticmethod
    def _normalise_crossref(raw: Dict[str, Any]) -> Dict[str, Any]:
        authors_raw = raw.get("author", [])
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors_raw]
        year = None
        dp = raw.get("published", {}).get("date-parts", [[]])
        if dp and dp[0]:
            year = dp[0][0]
        return {
            "title": " ".join(raw.get("title", ["Untitled"])),
            "authors": authors,
            "year": year,
            "abstract": raw.get("abstract", ""),
            "doi": raw.get("DOI"),
            "journal": raw.get("container-title", [""])[0] if raw.get("container-title") else "",
            "source": "crossref",
        }

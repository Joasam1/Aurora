"""Academic API Agent – fetches metadata from Semantic Scholar and Crossref."""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.academic_api_agent")


class AcademicAPIAgent(BaseAgent):
    """Query academic databases via their public APIs."""

    def get_name(self) -> str:
        return "academic_api_agent"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch papers from academic APIs.

        Expected keys:
            * ``"query"``      – search query.
            * ``"sources"``    – list of API sources to use.
            * ``"max_results"`` – result cap (default 20).
        """
        self.validate_task(task, ["query"])
        query: str = task["query"]
        sources: List[str] = task.get("sources", ["semantic_scholar", "crossref"])
        max_results: int = int(task.get("max_results", 20))

        all_papers: List[Dict[str, Any]] = []
        for source in sources:
            papers = self._fetch(source, query, max_results)
            all_papers.extend(papers)

        result = self.format_output(
            content={"papers": all_papers, "total": len(all_papers)},
            metadata={"sources": sources},
        )
        self.log_result(result)
        return result

    def _fetch(self, source: str, query: str, max_results: int) -> List[Dict[str, Any]]:
        if source == "semantic_scholar":
            return self._semantic_scholar(query, max_results)
        if source == "crossref":
            return self._crossref(query, max_results)
        logger.warning("Unknown academic source: %s", source)
        return []

    def _semantic_scholar(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            import os, requests

            headers = {}
            key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
            if key:
                headers["x-api-key"] = key

            params = {
                "query": query,
                "limit": min(max_results, 100),
                "fields": "title,authors,year,abstract,externalIds,citationCount",
            }
            resp = requests.get(
                "https://api.semanticscholar.org/graph/v1/paper/search",
                params=params,
                headers=headers,
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json().get("data", [])
            results = []
            for p in data:
                results.append({
                    "title": p.get("title"),
                    "authors": [a.get("name") for a in p.get("authors", [])],
                    "year": p.get("year"),
                    "abstract": p.get("abstract", ""),
                    "doi": p.get("externalIds", {}).get("DOI"),
                    "citation_count": p.get("citationCount", 0),
                    "source": "semantic_scholar",
                })
            return results
        except Exception as exc:  # noqa: BLE001
            logger.error("Semantic Scholar fetch failed: %s", exc)
            return []

    def _crossref(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        try:
            import os, requests

            params = {"query": query, "rows": min(max_results, 100)}
            email = os.getenv("CROSSREF_EMAIL", "aurora@example.com")
            headers = {"User-Agent": f"Aurora/0.1 (mailto:{email})"}
            resp = requests.get(
                "https://api.crossref.org/works",
                params=params,
                headers=headers,
                timeout=15,
            )
            resp.raise_for_status()
            items = resp.json().get("message", {}).get("items", [])
            results = []
            for item in items[:max_results]:
                authors_raw = item.get("author", [])
                authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors_raw]
                year = None
                dp = item.get("published", {}).get("date-parts", [[]])
                if dp and dp[0]:
                    year = dp[0][0]
                results.append({
                    "title": " ".join(item.get("title", ["Untitled"])),
                    "authors": authors,
                    "year": year,
                    "doi": item.get("DOI"),
                    "journal": (item.get("container-title") or [""])[0],
                    "source": "crossref",
                })
            return results
        except Exception as exc:  # noqa: BLE001
            logger.error("Crossref fetch failed: %s", exc)
            return []

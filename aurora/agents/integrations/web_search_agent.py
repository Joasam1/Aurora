"""Web Search Agent – retrieves information from the web."""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.web_search_agent")


class WebSearchAgent(BaseAgent):
    """Perform web searches to supplement academic sources."""

    def get_name(self) -> str:
        return "web_search_agent"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Search the web for *task["query"]*.

        Expected keys:
            * ``"query"``       – search string.
            * ``"max_results"`` – result cap (default 10).
        """
        self.validate_task(task, ["query"])
        query: str = task["query"]
        max_results: int = int(task.get("max_results", 10))

        results = self._search(query, max_results)
        result = self.format_output(
            content={"results": results, "count": len(results)},
            metadata={"query": query},
        )
        self.log_result(result)
        return result

    def _search(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        """Try SerpAPI first, then fall back to Brave Search API."""
        import os

        serpapi_key = os.getenv("SERPAPI_KEY")
        if serpapi_key:
            return self._serp_search(query, max_results, serpapi_key)

        brave_key = os.getenv("BRAVE_SEARCH_API_KEY")
        if brave_key:
            return self._brave_search(query, max_results, brave_key)

        logger.warning("No web search API key configured; returning empty results.")
        return []

    def _serp_search(self, query: str, max_results: int, api_key: str) -> List[Dict[str, Any]]:
        try:
            import requests

            params = {"engine": "google", "q": query, "num": max_results, "api_key": api_key}
            resp = requests.get("https://serpapi.com/search", params=params, timeout=15)
            resp.raise_for_status()
            organic = resp.json().get("organic_results", [])
            return [
                {"title": r.get("title"), "url": r.get("link"), "snippet": r.get("snippet"), "source": "serpapi"}
                for r in organic[:max_results]
            ]
        except Exception as exc:  # noqa: BLE001
            logger.error("SerpAPI search failed: %s", exc)
            return []

    def _brave_search(self, query: str, max_results: int, api_key: str) -> List[Dict[str, Any]]:
        try:
            import requests

            headers = {"Accept": "application/json", "Accept-Encoding": "gzip", "X-Subscription-Token": api_key}
            params = {"q": query, "count": max_results}
            resp = requests.get(
                "https://api.search.brave.com/res/v1/web/search",
                headers=headers,
                params=params,
                timeout=15,
            )
            resp.raise_for_status()
            results_raw = resp.json().get("web", {}).get("results", [])
            return [
                {"title": r.get("title"), "url": r.get("url"), "snippet": r.get("description"), "source": "brave"}
                for r in results_raw[:max_results]
            ]
        except Exception as exc:  # noqa: BLE001
            logger.error("Brave Search failed: %s", exc)
            return []

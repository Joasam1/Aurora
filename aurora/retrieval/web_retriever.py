"""Web Retriever – fetches and ranks web search results."""
from __future__ import annotations

import logging
from typing import Any, Dict, List

from aurora.utils.web_scraper import WebScraper

logger = logging.getLogger("aurora.retrieval.web_retriever")


class WebRetriever:
    """Retrieve web content for a research query."""

    def __init__(self, max_results: int = 10, scrape_pages: bool = False) -> None:
        self.max_results = max_results
        self.scrape_pages = scrape_pages
        self.scraper = WebScraper()

    def retrieve(self, query: str, urls: List[str] | None = None) -> List[Dict[str, Any]]:
        """Fetch web content.

        Args:
            query: Research query (used for relevance scoring if scraping).
            urls:  Explicit list of URLs to fetch.  If ``None``, uses search agent.

        Returns:
            List of page content dicts.
        """
        if urls:
            results = self.scraper.fetch_many(urls[: self.max_results])
        else:
            results = self._search_and_fetch(query)

        if self.scrape_pages:
            results = self._rank_by_relevance(results, query)

        return results

    def _search_and_fetch(self, query: str) -> List[Dict[str, Any]]:
        """Use the web search agent to get URLs, then optionally scrape."""
        try:
            from aurora.agents.integrations.web_search_agent import WebSearchAgent

            agent = WebSearchAgent()
            search_result = agent.run({"query": query, "max_results": self.max_results})
            search_hits = search_result.get("result", {}).get("results", [])

            if self.scrape_pages:
                urls = [h["url"] for h in search_hits if h.get("url")]
                return self.scraper.fetch_many(urls)
            # Return search snippets without full scraping
            return [
                {
                    "url": h.get("url", ""),
                    "title": h.get("title", ""),
                    "text": h.get("snippet", ""),
                    "source": "web_search",
                }
                for h in search_hits
            ]
        except Exception as exc:  # noqa: BLE001
            logger.error("Web retrieval failed: %s", exc)
            return []

    def _rank_by_relevance(
        self, results: List[Dict[str, Any]], query: str
    ) -> List[Dict[str, Any]]:
        """Simple keyword-overlap ranking."""
        query_words = set(query.lower().split())
        for r in results:
            text = (r.get("text", "") + " " + r.get("title", "")).lower()
            overlap = sum(1 for w in query_words if w in text)
            r["relevance_score"] = overlap
        return sorted(results, key=lambda x: x.get("relevance_score", 0), reverse=True)

"""Semantic Scholar API client."""
from __future__ import annotations

import logging
import os
import time
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger("aurora.api_clients.semantic_scholar")

_BASE_URL = "https://api.semanticscholar.org/graph/v1"
_RATE_LIMIT_DELAY = 0.5  # seconds between requests (unauthenticated: 1 req/s)


class SemanticScholarClient:
    """Client for the Semantic Scholar Graph API."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("SEMANTIC_SCHOLAR_API_KEY", "")
        self._session = requests.Session()
        if self.api_key:
            self._session.headers.update({"x-api-key": self.api_key})

    def search_papers(
        self,
        query: str,
        limit: int = 20,
        fields: str = "title,authors,year,abstract,externalIds,citationCount,referenceCount",
    ) -> List[Dict[str, Any]]:
        """Search for papers by keyword.

        Args:
            query:  Search string.
            limit:  Maximum number of results (capped at 100).
            fields: Comma-separated list of fields to return.

        Returns:
            List of paper metadata dicts.
        """
        url = f"{_BASE_URL}/paper/search"
        params = {"query": query, "limit": min(limit, 100), "fields": fields}
        try:
            resp = self._session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            time.sleep(_RATE_LIMIT_DELAY)
            return resp.json().get("data", [])
        except Exception as exc:  # noqa: BLE001
            logger.error("Semantic Scholar search failed: %s", exc)
            return []

    def get_paper(self, paper_id: str, fields: str = "title,authors,year,abstract,citations,references") -> Optional[Dict[str, Any]]:
        """Fetch a single paper by its Semantic Scholar ID or DOI.

        Args:
            paper_id: ``paperId``, ``DOI:…``, or ``arXiv:…`` identifier.
            fields:   Fields to return.

        Returns:
            Paper dict or ``None`` on failure.
        """
        url = f"{_BASE_URL}/paper/{paper_id}"
        params = {"fields": fields}
        try:
            resp = self._session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            time.sleep(_RATE_LIMIT_DELAY)
            return resp.json()
        except Exception as exc:  # noqa: BLE001
            logger.error("Semantic Scholar paper fetch failed: %s", exc)
            return None

    def get_citations(self, paper_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch papers that cite *paper_id*.

        Args:
            paper_id: Semantic Scholar paper identifier.
            limit:    Maximum results.

        Returns:
            List of citing paper metadata dicts.
        """
        url = f"{_BASE_URL}/paper/{paper_id}/citations"
        params = {"limit": limit, "fields": "title,authors,year,externalIds"}
        try:
            resp = self._session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            time.sleep(_RATE_LIMIT_DELAY)
            data = resp.json().get("data", [])
            return [item.get("citingPaper", {}) for item in data]
        except Exception as exc:  # noqa: BLE001
            logger.error("Citation fetch failed: %s", exc)
            return []

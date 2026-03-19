"""Crossref API client."""
from __future__ import annotations

import logging
import os
import time
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger("aurora.api_clients.crossref_client")

_BASE_URL = "https://api.crossref.org"


class CrossrefClient:
    """Client for the Crossref REST API."""

    def __init__(self) -> None:
        self.email = os.getenv("CROSSREF_EMAIL", "aurora@example.com")
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": f"Aurora/0.1 (mailto:{self.email})"
        })

    def search(
        self,
        query: str,
        rows: int = 20,
        sort: str = "relevance",
        filter_str: str = "",
    ) -> List[Dict[str, Any]]:
        """Search Crossref for works matching *query*.

        Args:
            query:      Free-text search string.
            rows:       Number of results.
            sort:       Sort order (``"relevance"``, ``"published"``).
            filter_str: Optional Crossref filter string (e.g. ``"type:journal-article"``).

        Returns:
            List of work metadata dicts.
        """
        params: Dict[str, Any] = {"query": query, "rows": min(rows, 1000), "sort": sort}
        if filter_str:
            params["filter"] = filter_str
        try:
            resp = self._session.get(f"{_BASE_URL}/works", params=params, timeout=15)
            resp.raise_for_status()
            return resp.json().get("message", {}).get("items", [])
        except Exception as exc:  # noqa: BLE001
            logger.error("Crossref search failed: %s", exc)
            return []

    def get_work(self, doi: str) -> Optional[Dict[str, Any]]:
        """Retrieve metadata for a work identified by *doi*.

        Args:
            doi: Digital Object Identifier string.

        Returns:
            Work metadata dict or ``None`` on failure.
        """
        try:
            resp = self._session.get(f"{_BASE_URL}/works/{doi}", timeout=15)
            resp.raise_for_status()
            return resp.json().get("message")
        except Exception as exc:  # noqa: BLE001
            logger.error("Crossref work fetch failed for %s: %s", doi, exc)
            return None

    def get_journal(self, issn: str) -> Optional[Dict[str, Any]]:
        """Retrieve journal metadata by ISSN.

        Args:
            issn: ISSN string.

        Returns:
            Journal metadata dict or ``None``.
        """
        try:
            resp = self._session.get(f"{_BASE_URL}/journals/{issn}", timeout=15)
            resp.raise_for_status()
            return resp.json().get("message")
        except Exception as exc:  # noqa: BLE001
            logger.error("Journal fetch failed for ISSN %s: %s", issn, exc)
            return None

    @staticmethod
    def normalise(item: Dict[str, Any]) -> Dict[str, Any]:
        """Normalise a raw Crossref item into Aurora's paper format.

        Args:
            item: Raw Crossref work dict.

        Returns:
            Normalised paper metadata dict.
        """
        authors_raw = item.get("author", [])
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors_raw]
        year = None
        dp = item.get("published", {}).get("date-parts", [[]])
        if dp and dp[0]:
            year = dp[0][0]
        return {
            "title": " ".join(item.get("title", ["Untitled"])),
            "authors": authors,
            "year": year,
            "doi": item.get("DOI", ""),
            "journal": (item.get("container-title") or [""])[0],
            "volume": item.get("volume", ""),
            "issue": item.get("issue", ""),
            "abstract": item.get("abstract", ""),
            "type": item.get("type", ""),
            "source": "crossref",
        }

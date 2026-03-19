"""World Bank API client."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger("aurora.api_clients.worldbank_api")

_BASE_URL = "https://api.worldbank.org/v2"


class WorldBankClient:
    """Client for the World Bank Open Data API."""

    def __init__(self) -> None:
        self._session = requests.Session()

    def get_indicator(
        self,
        indicator: str,
        country: str = "all",
        date_range: str = "2000:2023",
        per_page: int = 500,
    ) -> List[Dict[str, Any]]:
        """Fetch time-series data for a World Bank indicator.

        Args:
            indicator:  Indicator code (e.g. ``"NY.GDP.MKTP.CD"``).
            country:    ISO2 country code or ``"all"``.
            date_range: Date range string (``"YYYY:YYYY"``).
            per_page:   Results per page.

        Returns:
            List of data records.
        """
        url = f"{_BASE_URL}/country/{country}/indicator/{indicator}"
        params = {"format": "json", "date": date_range, "per_page": per_page}
        try:
            resp = self._session.get(url, params=params, timeout=20)
            resp.raise_for_status()
            payload = resp.json()
            if len(payload) < 2 or not payload[1]:
                return []
            return [self._normalise_record(r) for r in payload[1]]
        except Exception as exc:  # noqa: BLE001
            logger.error("World Bank indicator fetch failed: %s", exc)
            return []

    def search_indicators(self, query: str) -> List[Dict[str, Any]]:
        """Search for indicator codes matching *query*.

        Args:
            query: Search string.

        Returns:
            List of indicator metadata dicts.
        """
        url = f"{_BASE_URL}/indicator"
        params = {"format": "json", "source": 2, "per_page": 50, "searchTerm": query}
        try:
            resp = self._session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            payload = resp.json()
            if len(payload) < 2:
                return []
            return [
                {"id": i.get("id"), "name": i.get("name"), "sourceNote": i.get("sourceNote", "")}
                for i in payload[1] or []
            ]
        except Exception as exc:  # noqa: BLE001
            logger.error("Indicator search failed: %s", exc)
            return []

    def get_countries(self, income_level: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch a list of countries.

        Args:
            income_level: Optional filter (e.g. ``"LIC"`` for low-income).

        Returns:
            List of country dicts.
        """
        url = f"{_BASE_URL}/country"
        params: Dict[str, Any] = {"format": "json", "per_page": 300}
        if income_level:
            params["incomelevel"] = income_level
        try:
            resp = self._session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            payload = resp.json()
            if len(payload) < 2:
                return []
            return [
                {
                    "id": c.get("id"),
                    "iso2code": c.get("iso2Code"),
                    "name": c.get("name"),
                    "region": c.get("region", {}).get("value"),
                    "income_level": c.get("incomeLevel", {}).get("value"),
                }
                for c in payload[1] or []
            ]
        except Exception as exc:  # noqa: BLE001
            logger.error("Countries fetch failed: %s", exc)
            return []

    @staticmethod
    def _normalise_record(record: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "country": record.get("country", {}).get("value", ""),
            "country_code": record.get("countryiso3code", ""),
            "year": record.get("date"),
            "value": record.get("value"),
            "indicator": record.get("indicator", {}).get("id", ""),
            "indicator_name": record.get("indicator", {}).get("value", ""),
        }

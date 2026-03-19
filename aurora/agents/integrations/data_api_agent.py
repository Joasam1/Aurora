"""Data API Agent – fetches economic and social data from public APIs."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.data_api_agent")


class DataAPIAgent(BaseAgent):
    """Retrieve data from public statistical APIs (World Bank, IMF, etc.)."""

    def get_name(self) -> str:
        return "data_api_agent"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch data series.

        Expected keys:
            * ``"indicators"`` – list of indicator codes.
            * ``"countries"``  – list of ISO3 country codes.
            * ``"years"``      – ``[start_year, end_year]``.
            * ``"source"``     – ``"worldbank"`` | ``"imf"`` (default ``"worldbank"``).
        """
        indicators: List[str] = task.get("indicators", [])
        countries: List[str] = task.get("countries", ["WLD"])
        years: Optional[List[int]] = task.get("years")
        source: str = task.get("source", "worldbank")

        if not indicators:
            return self.format_output(content=[], status="error", metadata={"error": "No indicators specified."})

        data = self._fetch(source, indicators, countries, years)
        result = self.format_output(
            content={"data": data, "rows": len(data)},
            metadata={"source": source, "indicators": indicators},
        )
        self.log_result(result)
        return result

    def _fetch(
        self,
        source: str,
        indicators: List[str],
        countries: List[str],
        years: Optional[List[int]],
    ) -> List[Dict[str, Any]]:
        if source == "worldbank":
            return self._worldbank(indicators, countries, years)
        logger.warning("Source '%s' not implemented.", source)
        return []

    def _worldbank(
        self,
        indicators: List[str],
        countries: List[str],
        years: Optional[List[int]],
    ) -> List[Dict[str, Any]]:
        try:
            import requests

            rows: List[Dict[str, Any]] = []
            country_str = ";".join(countries)
            year_range = f"{years[0]}:{years[1]}" if years else "2000:2023"

            for indicator in indicators:
                url = (
                    f"https://api.worldbank.org/v2/country/{country_str}"
                    f"/indicator/{indicator}?format=json&date={year_range}&per_page=1000"
                )
                resp = requests.get(url, timeout=20)
                if resp.status_code != 200:
                    logger.warning("World Bank API returned %d for %s", resp.status_code, indicator)
                    continue
                payload = resp.json()
                if len(payload) < 2 or not payload[1]:
                    continue
                for record in payload[1]:
                    rows.append({
                        "indicator_code": indicator,
                        "indicator_name": record.get("indicator", {}).get("value", ""),
                        "country": record.get("country", {}).get("value", ""),
                        "country_code": record.get("countryiso3code", ""),
                        "year": record.get("date"),
                        "value": record.get("value"),
                        "unit": record.get("unit", ""),
                    })
            return rows
        except Exception as exc:  # noqa: BLE001
            logger.error("World Bank API call failed: %s", exc)
            return []

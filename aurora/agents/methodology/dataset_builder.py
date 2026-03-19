"""Dataset Builder – assembles research datasets from API and local sources."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.dataset_builder")


class DatasetBuilder(BaseAgent):
    """Construct structured datasets for research analysis."""

    def get_name(self) -> str:
        return "dataset_builder"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Build a dataset.

        Expected keys:
            * ``"variables"`` – list of variable names to collect.
            * ``"sources"``   – list of data sources (e.g. ``["worldbank"]``).
            * ``"countries"`` – optional list of country codes.
            * ``"years"``     – optional ``[start_year, end_year]``.
            * ``"output_path"`` – CSV destination.
        """
        variables: List[str] = task.get("variables", [])
        sources: List[str] = task.get("sources", [])
        countries: List[str] = task.get("countries", [])
        years: Optional[List[int]] = task.get("years")
        output_path = Path(task.get("output_path", "aurora/outputs/datasets/dataset.csv"))

        datasets: List[Dict[str, Any]] = []
        for source in sources:
            data = self._fetch_source(source, variables, countries, years)
            if data:
                datasets.extend(data)

        merged = self._merge_datasets(datasets)
        saved_path = self._save_dataset(merged, output_path)

        result = self.format_output(
            content={"rows": len(merged), "columns": list(merged[0].keys()) if merged else [], "path": str(saved_path)},
        )
        self.log_result(result)
        return result

    def _fetch_source(
        self,
        source: str,
        variables: List[str],
        countries: List[str],
        years: Optional[List[int]],
    ) -> List[Dict[str, Any]]:
        if source == "worldbank":
            return self._fetch_worldbank(variables, countries, years)
        logger.warning("Unknown data source: %s", source)
        return []

    def _fetch_worldbank(
        self,
        variables: List[str],
        countries: List[str],
        years: Optional[List[int]],
    ) -> List[Dict[str, Any]]:
        try:
            import requests

            rows: List[Dict[str, Any]] = []
            country_str = ";".join(countries) if countries else "all"
            year_range = f"{years[0]}:{years[1]}" if years else "2000:2023"

            for indicator in variables[:5]:  # limit API calls
                url = (
                    f"https://api.worldbank.org/v2/country/{country_str}"
                    f"/indicator/{indicator}?format=json&date={year_range}&per_page=500"
                )
                resp = requests.get(url, timeout=20)
                if resp.status_code != 200:
                    continue
                data = resp.json()
                if len(data) < 2:
                    continue
                for record in data[1] or []:
                    rows.append({
                        "country": record.get("country", {}).get("value"),
                        "country_code": record.get("countryiso3code"),
                        "year": record.get("date"),
                        "indicator": indicator,
                        "value": record.get("value"),
                    })
            return rows
        except Exception as exc:  # noqa: BLE001
            logger.error("World Bank fetch failed: %s", exc)
            return []

    def _merge_datasets(self, datasets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return datasets

    def _save_dataset(self, data: List[Dict[str, Any]], path: Path) -> Path:
        try:
            import csv

            path.parent.mkdir(parents=True, exist_ok=True)
            if not data:
                path.write_text("")
                return path
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=list(data[0].keys()))
                writer.writeheader()
                writer.writerows(data)
            logger.info("Dataset saved → %s (%d rows)", path, len(data))
        except Exception as exc:  # noqa: BLE001
            logger.error("Dataset save failed: %s", exc)
        return path

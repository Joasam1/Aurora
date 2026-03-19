"""Trend Detector – identifies temporal trends in research topics."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent


class TrendDetector(BaseAgent):
    """Detect publication trends and emerging topics over time."""

    def get_name(self) -> str:
        return "trend_detector"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Detect trends from the paper collection.

        Expected keys:
            * ``"papers"``   – list of paper dicts (must include ``"year"``).
            * ``"query"``    – research topic.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        query: str = task.get("query", "")

        trends = self._analyse_trends(papers, query)
        result = self.format_output(content=trends, metadata={"paper_count": len(papers)})
        self.log_result(result)
        return result

    def _analyse_trends(self, papers: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        by_year: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        for p in papers:
            year = p.get("year")
            if year:
                by_year[int(year)].append(p)

        annual_counts = {year: len(papers_list) for year, papers_list in sorted(by_year.items())}
        growth = self._calculate_growth(annual_counts)
        keyword_trends = self._keyword_trends_by_year(by_year)

        return {
            "topic": query,
            "annual_publication_counts": annual_counts,
            "growth_rate": growth,
            "emerging_keywords": keyword_trends.get("emerging", []),
            "declining_keywords": keyword_trends.get("declining", []),
            "peak_year": max(annual_counts, key=annual_counts.get) if annual_counts else None,
            "trend_direction": self._classify_trend(growth),
        }

    def _calculate_growth(self, annual_counts: Dict[int, int]) -> float:
        years = sorted(annual_counts.keys())
        if len(years) < 2:
            return 0.0
        first_half = years[: len(years) // 2]
        second_half = years[len(years) // 2:]
        avg_first = sum(annual_counts[y] for y in first_half) / len(first_half)
        avg_second = sum(annual_counts[y] for y in second_half) / len(second_half)
        if avg_first == 0:
            return 1.0 if avg_second > 0 else 0.0
        return (avg_second - avg_first) / avg_first

    def _keyword_trends_by_year(
        self, by_year: Dict[int, List[Dict[str, Any]]]
    ) -> Dict[str, List[str]]:
        years = sorted(by_year.keys())
        if len(years) < 2:
            return {"emerging": [], "declining": []}

        early_years = years[: max(1, len(years) // 3)]
        late_years = years[len(years) - max(1, len(years) // 3):]

        def collect_words(yr_list: List[int]) -> Dict[str, int]:
            freq: Dict[str, int] = defaultdict(int)
            stop = {"the", "a", "an", "of", "in", "and", "or", "to", "for"}
            for yr in yr_list:
                for paper in by_year[yr]:
                    text = paper.get("abstract", "") + " " + paper.get("title", "")
                    for w in text.lower().split():
                        w = w.strip(".,;:")
                        if len(w) > 4 and w not in stop:
                            freq[w] += 1
            return dict(freq)

        early = collect_words(early_years)
        late = collect_words(late_years)

        emerging = sorted(
            [w for w in late if late[w] > early.get(w, 0) * 1.5 and late[w] >= 2],
            key=lambda w: late[w] - early.get(w, 0),
            reverse=True,
        )[:10]
        declining = sorted(
            [w for w in early if early[w] > late.get(w, 0) * 1.5 and early[w] >= 2],
            key=lambda w: early[w] - late.get(w, 0),
            reverse=True,
        )[:10]

        return {"emerging": emerging, "declining": declining}

    def _classify_trend(self, growth: float) -> str:
        if growth > 0.3:
            return "rapidly_growing"
        if growth > 0.0:
            return "growing"
        if growth > -0.1:
            return "stable"
        return "declining"

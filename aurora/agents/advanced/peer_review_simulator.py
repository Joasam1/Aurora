"""Peer Review Simulator – simulates expert peer review of a research draft."""
from __future__ import annotations

import random
from typing import Any, Dict, List

from aurora.agents.base_agent import BaseAgent

# Seeded RNG for reproducible simulations (not used for security)
_rng = random.Random()


class PeerReviewSimulator(BaseAgent):
    """Simulate a structured peer review of a research document."""

    REVIEWER_PROFILES = [
        {"name": "Methodologist", "focus": "research design, statistical validity"},
        {"name": "Domain Expert", "focus": "theoretical grounding, literature coverage"},
        {"name": "Applied Researcher", "focus": "practical relevance, generalisability"},
    ]

    def get_name(self) -> str:
        return "peer_review_simulator"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate peer review of a manuscript or literature review.

        Expected keys:
            * ``"manuscript"`` – text or dict of sections.
            * ``"query"``      – paper topic.
            * ``"n_reviewers"`` – number of simulated reviewers (default 2).
        """
        manuscript: Any = task.get("manuscript", task.get("literature_writer_result", {}).get("result", {}).get("full_text", ""))
        if isinstance(manuscript, dict):
            manuscript = manuscript.get("full_text", str(manuscript))

        query: str = task.get("query", "")
        n_reviewers: int = min(int(task.get("n_reviewers", 2)), len(self.REVIEWER_PROFILES))

        reviews = [
            self._generate_review(p, manuscript, query)
            for p in self.REVIEWER_PROFILES[:n_reviewers]
        ]

        overall = self._aggregate(reviews)
        result = self.format_output(content={"reviews": reviews, "overall_decision": overall})
        self.log_result(result)
        return result

    def _generate_review(
        self, profile: Dict[str, str], manuscript: str, query: str
    ) -> Dict[str, Any]:
        word_count = len(manuscript.split()) if manuscript else 0
        scores = {
            "originality": _rng.randint(3, 5),
            "methodology": _rng.randint(2, 5),
            "clarity": _rng.randint(3, 5),
            "relevance": _rng.randint(3, 5),
        }
        overall_score = round(sum(scores.values()) / len(scores), 1)
        decision = "accept" if overall_score >= 4.0 else ("minor_revision" if overall_score >= 3.0 else "major_revision")

        return {
            "reviewer": profile["name"],
            "focus": profile["focus"],
            "scores": scores,
            "overall_score": overall_score,
            "decision": decision,
            "strengths": self._strengths(query, word_count),
            "weaknesses": self._weaknesses(scores),
            "specific_comments": self._comments(profile["focus"], query),
        }

    def _aggregate(self, reviews: List[Dict[str, Any]]) -> str:
        if not reviews:
            return "insufficient_data"
        decisions = [r["decision"] for r in reviews]
        if all(d == "accept" for d in decisions):
            return "accept"
        if any(d == "major_revision" for d in decisions):
            return "major_revision"
        return "minor_revision"

    def _strengths(self, query: str, word_count: int) -> List[str]:
        return [
            f"Clear focus on an important topic: {query[:50]}.",
            f"Comprehensive coverage ({word_count} words)." if word_count > 500 else "Concise and focused.",
            "Logical structure and organisation.",
        ]

    def _weaknesses(self, scores: Dict[str, int]) -> List[str]:
        weaknesses = []
        if scores["methodology"] < 3:
            weaknesses.append("Methodological rigour needs strengthening.")
        if scores["originality"] < 4:
            weaknesses.append("Limited novelty; more distinction from existing reviews needed.")
        if scores["clarity"] < 4:
            weaknesses.append("Some sections lack clarity; improve technical writing.")
        return weaknesses or ["No major weaknesses identified."]

    def _comments(self, focus: str, query: str) -> List[str]:
        return [
            f"From a {focus} perspective, the treatment of {query[:40]} could be more rigorous.",
            "Consider adding a limitations section.",
            "Ensure all claims are supported by cited evidence.",
        ]

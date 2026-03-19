"""Concept Mapper – builds a concept map from key terms in the literature."""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Tuple

from aurora.agents.base_agent import BaseAgent


class ConceptMapper(BaseAgent):
    """Extract concepts and their relationships from text corpora."""

    def get_name(self) -> str:
        return "concept_mapper"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Build a concept map.

        Expected keys:
            * ``"papers"`` – list of paper dicts with ``"text"`` or ``"abstract"``.
            * ``"query"``  – research topic.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        query: str = task.get("query", "")
        texts = [p.get("text", p.get("abstract", "")) for p in papers]

        nodes, edges = self._build_map(query, texts)
        result = self.format_output(
            content={"nodes": nodes, "edges": edges, "concept_count": len(nodes)},
        )
        self.log_result(result)
        return result

    def _build_map(
        self, query: str, texts: List[str]
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        all_text = " ".join(texts)
        concepts = self._extract_concepts(all_text)
        nodes = [{"id": c, "label": c, "frequency": freq} for c, freq in concepts]
        edges = self._infer_edges(concepts, all_text)
        return nodes, edges

    def _extract_concepts(self, text: str) -> List[Tuple[str, int]]:
        stop = {
            "the", "a", "an", "of", "in", "and", "or", "to", "for", "on", "with",
            "this", "that", "is", "are", "was", "were", "be", "been", "have", "has",
            "had", "by", "at", "from", "as", "it", "its", "we", "they", "which",
        }
        words = [
            w.lower().strip(".,;:()[]\"'?!")
            for w in text.split()
            if len(w) > 4
        ]
        concepts = Counter(w for w in words if w not in stop)
        return concepts.most_common(30)

    def _infer_edges(
        self,
        concepts: List[Tuple[str, int]],
        text: str,
    ) -> List[Dict[str, Any]]:
        edges: List[Dict[str, Any]] = []
        concept_list = [c for c, _ in concepts[:20]]
        # Co-occurrence within a 50-word window
        words = text.lower().split()
        for i, word in enumerate(words):
            if word in concept_list:
                window = words[max(0, i - 25): i + 25]
                for other in concept_list:
                    if other != word and other in window:
                        pair = tuple(sorted([word, other]))
                        # Avoid duplicate edge entries
                        if not any(e["source"] == pair[0] and e["target"] == pair[1] for e in edges):
                            edges.append({"source": pair[0], "target": pair[1], "weight": 1})
        return edges[:50]

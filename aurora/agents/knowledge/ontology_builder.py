"""Ontology Builder – constructs domain ontologies from research corpora."""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List, Set, Tuple

from aurora.agents.base_agent import BaseAgent


class OntologyBuilder(BaseAgent):
    """Build a domain ontology (concepts, hierarchies, relations) from texts."""

    def get_name(self) -> str:
        return "ontology_builder"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Build an ontology.

        Expected keys:
            * ``"papers"`` – list of paper dicts.
            * ``"query"``  – domain topic.
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        query: str = task.get("query", "")

        texts = [p.get("text", p.get("abstract", "")) for p in papers]
        ontology = self._build_ontology(query, texts)

        result = self.format_output(content=ontology)
        self.log_result(result)
        return result

    def _build_ontology(self, query: str, texts: List[str]) -> Dict[str, Any]:
        all_text = " ".join(texts)
        concepts = self._extract_concepts(all_text)
        top_concepts = [c for c, _ in concepts.most_common(30)]

        classes = self._infer_classes(top_concepts)
        relations = self._infer_relations(top_concepts, all_text)
        hierarchy = self._build_hierarchy(classes)

        return {
            "domain": query,
            "concepts": top_concepts,
            "classes": classes,
            "relations": relations,
            "hierarchy": hierarchy,
            "concept_count": len(top_concepts),
        }

    def _extract_concepts(self, text: str) -> Counter:
        stop = {
            "the", "a", "an", "of", "in", "and", "or", "to", "for", "on", "with",
            "this", "that", "is", "are", "was", "were", "have", "has", "by", "at",
            "from", "as", "it", "we", "they", "which", "been", "not", "but", "also",
        }
        words = [w.lower().strip(".,;:()[]") for w in text.split() if len(w) > 4]
        return Counter(w for w in words if w not in stop)

    def _infer_classes(self, concepts: List[str]) -> List[Dict[str, Any]]:
        return [
            {"id": f"cls_{i}", "label": concept, "type": "Concept"}
            for i, concept in enumerate(concepts[:20])
        ]

    def _infer_relations(self, concepts: List[str], text: str) -> List[Dict[str, str]]:
        relations: List[Dict[str, str]] = []
        words = text.lower().split()
        for i, word in enumerate(words):
            if word in concepts and i + 2 < len(words):
                relation_word = words[i + 1]
                next_word = words[i + 2].strip(".,")
                if relation_word in ("is", "are", "includes", "affects", "causes") and next_word in concepts:
                    relations.append({"source": word, "relation": relation_word, "target": next_word})
        return relations[:20]

    def _build_hierarchy(self, classes: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not classes:
            return {}
        root = classes[0]["label"]
        children = {c["label"]: [] for c in classes}
        # Simple heuristic: every odd-indexed concept is a child of the even-indexed one
        labels = [c["label"] for c in classes]
        for i in range(1, len(labels)):
            parent = labels[(i - 1) // 2]
            if parent != labels[i]:
                children[parent].append(labels[i])
        return {"root": root, "children": children}

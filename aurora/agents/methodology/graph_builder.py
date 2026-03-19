"""Graph Builder – constructs knowledge and citation graphs."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.graph_builder")


class GraphBuilder(BaseAgent):
    """Build directed graphs from paper citation networks and concept maps."""

    def get_name(self) -> str:
        return "graph_builder"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Build a graph from papers.

        Expected keys:
            * ``"papers"``     – list of paper dicts.
            * ``"graph_type"`` – ``"citation"`` | ``"concept"`` | ``"author"`` (default ``"citation"``).
        """
        papers: List[Dict[str, Any]] = task.get("papers", [])
        graph_type: str = task.get("graph_type", "citation")

        if graph_type == "citation":
            graph = self._build_citation_graph(papers)
        elif graph_type == "concept":
            graph = self._build_concept_graph(papers)
        elif graph_type == "author":
            graph = self._build_author_graph(papers)
        else:
            graph = self._build_citation_graph(papers)

        result = self.format_output(
            content=graph,
            metadata={"graph_type": graph_type, "paper_count": len(papers)},
        )
        self.log_result(result)
        return result

    def _build_citation_graph(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        nodes = []
        edges = []
        for paper in papers:
            paper_id = paper.get("doi") or paper.get("title", "unknown")
            nodes.append({
                "id": paper_id,
                "label": paper.get("title", "")[:60],
                "year": paper.get("year"),
                "authors": paper.get("authors", [])[:2],
            })
            for ref in paper.get("references", []):
                ref_id = ref.get("doi") or ref.get("title", "")
                if ref_id:
                    edges.append({"source": paper_id, "target": ref_id, "type": "cites"})

        return {
            "graph_type": "citation",
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges),
            "metrics": self._graph_metrics(nodes, edges),
        }

    def _build_concept_graph(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        from collections import Counter

        word_freq: Counter = Counter()
        for paper in papers:
            text = paper.get("abstract", "") + " " + paper.get("title", "")
            for w in text.lower().split():
                if len(w) > 5:
                    word_freq[w] += 1

        top_concepts = [w for w, _ in word_freq.most_common(20)]
        nodes = [{"id": c, "label": c, "size": word_freq[c]} for c in top_concepts]
        edges = [
            {"source": top_concepts[i], "target": top_concepts[j], "weight": 1}
            for i in range(len(top_concepts))
            for j in range(i + 1, min(i + 3, len(top_concepts)))
        ]

        return {
            "graph_type": "concept",
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges),
        }

    def _build_author_graph(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        from itertools import combinations

        author_papers: Dict[str, List[str]] = {}
        for paper in papers:
            title = paper.get("title", "")
            for author in paper.get("authors", []):
                author_papers.setdefault(author, []).append(title)

        nodes = [{"id": a, "label": a, "paper_count": len(p)} for a, p in author_papers.items()]
        edges = []
        for paper in papers:
            authors = paper.get("authors", [])
            for a1, a2 in combinations(authors, 2):
                edges.append({"source": a1, "target": a2, "weight": 1, "type": "co-author"})

        return {
            "graph_type": "author",
            "nodes": nodes,
            "edges": edges,
            "node_count": len(nodes),
            "edge_count": len(edges),
        }

    def _graph_metrics(
        self, nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        if not nodes:
            return {}
        in_degree: Dict[str, int] = {}
        for e in edges:
            in_degree[e["target"]] = in_degree.get(e["target"], 0) + 1
        most_cited = max(in_degree, key=in_degree.get) if in_degree else None  # type: ignore[arg-type]
        return {
            "density": len(edges) / max(len(nodes) * (len(nodes) - 1), 1),
            "most_cited_node": most_cited,
            "average_in_degree": sum(in_degree.values()) / max(len(nodes), 1),
        }

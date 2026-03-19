"""Knowledge Graph Agent – maintains a persistent knowledge graph."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from aurora.agents.base_agent import BaseAgent

logger = logging.getLogger("aurora.agents.knowledge_graph_agent")


class KnowledgeGraphAgent(BaseAgent):
    """Build, update, and query an in-memory knowledge graph persisted as JSON."""

    def __init__(self, config: Optional[Any] = None) -> None:
        super().__init__(config)
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._edges: List[Dict[str, Any]] = []
        self._graph_path = Path("aurora/memory/knowledge_graph.json")

    def get_name(self) -> str:
        return "knowledge_graph_agent"

    def run(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Update the knowledge graph from task results.

        Expected keys:
            * ``"operation"`` – ``"add"`` | ``"query"`` | ``"save"`` | ``"load"`` (default ``"add"``).
            * ``"nodes"``     – list of node dicts (for ``"add"``).
            * ``"edges"``     – list of edge dicts (for ``"add"``).
            * ``"query_node"`` – node id to query (for ``"query"``).
        """
        operation: str = task.get("operation", "add")

        if operation == "add":
            self._add_from_task(task)
        elif operation == "query":
            node_id = task.get("query_node")
            neighbours = self.get_neighbours(node_id) if node_id else []
            result = self.format_output(content={"neighbours": neighbours})
            self.log_result(result)
            return result
        elif operation == "save":
            self.save()
        elif operation == "load":
            self.load()

        snapshot = {
            "node_count": len(self._nodes),
            "edge_count": len(self._edges),
            "sample_nodes": list(self._nodes.keys())[:10],
        }
        result = self.format_output(content=snapshot)
        self.log_result(result)
        return result

    def add_node(self, node_id: str, attributes: Dict[str, Any]) -> None:
        """Add or update a node."""
        self._nodes[node_id] = {**self._nodes.get(node_id, {}), **attributes, "id": node_id}

    def add_edge(self, source: str, target: str, relation: str, weight: float = 1.0) -> None:
        """Add a directed edge."""
        self._edges.append({"source": source, "target": target, "relation": relation, "weight": weight})

    def get_neighbours(self, node_id: str) -> List[Dict[str, Any]]:
        """Return all nodes directly connected to *node_id*."""
        neighbours = []
        for edge in self._edges:
            if edge["source"] == node_id:
                target_node = self._nodes.get(edge["target"], {"id": edge["target"]})
                neighbours.append({"node": target_node, "relation": edge["relation"], "direction": "outgoing"})
            elif edge["target"] == node_id:
                source_node = self._nodes.get(edge["source"], {"id": edge["source"]})
                neighbours.append({"node": source_node, "relation": edge["relation"], "direction": "incoming"})
        return neighbours

    def save(self) -> None:
        """Persist the graph to disk."""
        self._graph_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"nodes": self._nodes, "edges": self._edges}
        with open(self._graph_path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        logger.info("Knowledge graph saved → %s", self._graph_path)

    def load(self) -> None:
        """Load graph from disk (if the file exists)."""
        if not self._graph_path.exists():
            logger.debug("No knowledge graph file found at %s.", self._graph_path)
            return
        with open(self._graph_path, encoding="utf-8") as fh:
            payload = json.load(fh)
        self._nodes = payload.get("nodes", {})
        self._edges = payload.get("edges", [])
        logger.info("Knowledge graph loaded (%d nodes, %d edges).", len(self._nodes), len(self._edges))

    def _add_from_task(self, task: Dict[str, Any]) -> None:
        for node in task.get("nodes", []):
            node_id = node.get("id") or node.get("label", "")
            if node_id:
                self.add_node(node_id, node)
        for edge in task.get("edges", []):
            self.add_edge(
                source=edge.get("source", ""),
                target=edge.get("target", ""),
                relation=edge.get("relation", "related_to"),
                weight=float(edge.get("weight", 1.0)),
            )

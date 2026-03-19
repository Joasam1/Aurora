"""Nexus mode activation."""
from __future__ import annotations

from typing import Any, Dict

from aurora.core.aurora_engine import AuroraEngine
from aurora.core.config import Config


class NexusMode:
    """Activate and configure Aurora in Nexus mode (full integration)."""

    MODE = "nexus"

    def __init__(self) -> None:
        self.config = Config(mode=self.MODE)
        self.engine = AuroraEngine()

    def activate(self) -> AuroraEngine:
        """Initialise and return the engine in Nexus mode."""
        self.engine.initialize(mode=self.MODE)
        return self.engine

    def get_description(self) -> str:
        return (
            "Nexus mode: Full-power research assistant with all agents enabled, "
            "integrating local PDFs, web search, Semantic Scholar, Crossref, and "
            "World Bank data APIs."
        )

    def get_available_agents(self) -> list:
        return [
            "paper_analyzer", "knowledge_synthesizer", "literature_writer",
            "citation_agent", "research_planner", "literature_discovery",
            "paper_collector", "gap_detector", "hypothesis_generator",
            "concept_mapper", "variable_extractor", "trend_detector",
            "methodology_advisor", "model_advisor", "dataset_builder",
            "graph_builder", "policy_analyzer", "peer_review_simulator",
            "web_search_agent", "academic_api_agent", "data_api_agent",
            "ontology_builder", "reasoning_engine", "knowledge_graph_agent",
        ]

    def get_settings(self) -> Dict[str, Any]:
        return {
            "mode": self.MODE,
            "llm_provider": "openai",
            "model": "gpt-4o",
            "retrieval_sources": ["local_corpus", "web", "semantic_scholar", "crossref", "worldbank"],
            "top_k": 25,
        }

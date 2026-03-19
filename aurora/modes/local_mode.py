"""Local mode activation."""
from __future__ import annotations

from typing import Any, Dict

from aurora.core.aurora_engine import AuroraEngine
from aurora.core.config import Config


class LocalMode:
    """Activate and configure Aurora in Local mode (PDF + Web)."""

    MODE = "local"

    def __init__(self) -> None:
        self.config = Config(mode=self.MODE)
        self.engine = AuroraEngine()

    def activate(self) -> AuroraEngine:
        """Initialise and return the engine in Local mode."""
        self.engine.initialize(mode=self.MODE)
        return self.engine

    def get_description(self) -> str:
        return (
            "Local mode: Extended research assistant with local PDF corpus "
            "and real-time web search. No proprietary academic API keys required."
        )

    def get_available_agents(self) -> list:
        return [
            "paper_analyzer", "knowledge_synthesizer", "literature_writer",
            "citation_agent", "research_planner", "literature_discovery",
            "paper_collector", "gap_detector", "hypothesis_generator",
            "concept_mapper", "variable_extractor", "trend_detector",
            "web_search_agent",
        ]

    def get_settings(self) -> Dict[str, Any]:
        return {
            "mode": self.MODE,
            "llm_provider": "openai",
            "model": self.config.openai_model,
            "retrieval_sources": ["local_corpus", "web"],
            "top_k": self.config.top_k,
        }

"""Core mode activation."""
from __future__ import annotations

from typing import Any, Dict

from aurora.core.aurora_engine import AuroraEngine
from aurora.core.config import Config


class CoreMode:
    """Activate and configure Aurora in Core mode."""

    MODE = "core"

    def __init__(self) -> None:
        self.config = Config(mode=self.MODE)
        self.engine = AuroraEngine()

    def activate(self) -> AuroraEngine:
        """Initialise and return the engine in Core mode."""
        self.engine.initialize(mode=self.MODE)
        return self.engine

    def get_description(self) -> str:
        return (
            "Core mode: Lightweight research assistant using LLM reasoning "
            "and locally uploaded PDFs only. No external API calls."
        )

    def get_available_agents(self) -> list:
        return [
            "paper_analyzer", "knowledge_synthesizer", "literature_writer",
            "citation_agent", "research_planner", "gap_detector",
            "hypothesis_generator", "concept_mapper",
        ]

    def get_settings(self) -> Dict[str, Any]:
        return {
            "mode": self.MODE,
            "llm_provider": "openai",
            "model": self.config.openai_model,
            "retrieval_sources": ["local_corpus"],
            "top_k": self.config.top_k,
        }

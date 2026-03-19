"""Setup Aurora directory structure."""
from __future__ import annotations

from pathlib import Path


DIRECTORIES = [
    "aurora/memory/core",
    "aurora/memory/local",
    "aurora/memory/nexus",
    "aurora/memory/embeddings",
    "aurora/memory/vector_store",
    "aurora/memory/long_term",
    "aurora/memory/short_term",
    "aurora/memory/metadata",
    "aurora/memory/cache",
    "aurora/data/pdfs",
    "aurora/data/web_cache",
    "aurora/data/api_data",
    "aurora/outputs/core",
    "aurora/outputs/local",
    "aurora/outputs/nexus",
    "aurora/outputs/literature_reviews",
    "aurora/outputs/datasets",
    "aurora/outputs/hypotheses",
    "aurora/outputs/research_questions",
    "aurora/outputs/reports",
    "aurora/outputs/logs",
    "aurora/outputs/logs/agent_logs",
]


def setup() -> None:
    """Create all required Aurora directories and .gitkeep files."""
    for directory in DIRECTORIES:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        gitkeep = path / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.touch()
        print(f"✓ {path}")
    print("\n✅ Aurora directories set up successfully.")


if __name__ == "__main__":
    setup()

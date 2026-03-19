"""Core runtime configuration for Aurora."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv

# Load .env if present
load_dotenv(dotenv_path=Path(__file__).parent.parent / "config" / ".env", override=False)

_BASE_DIR = Path(__file__).parent.parent  # aurora/


def _load_yaml(path: Path) -> Dict[str, Any]:
    """Load a YAML file, returning an empty dict on failure."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return yaml.safe_load(fh) or {}
    except FileNotFoundError:
        return {}


class Config:
    """Central configuration object.

    Merges ``settings.yaml`` with the active-mode YAML, then overlays
    environment variables.
    """

    def __init__(self, mode: Optional[str] = None) -> None:
        self._base = _load_yaml(_BASE_DIR / "config" / "settings.yaml")
        self.mode: str = mode or os.getenv("AURORA_MODE", self._base.get("app", {}).get("default_mode", "core"))
        self._mode_cfg = _load_yaml(_BASE_DIR / "config" / "modes" / f"{self.mode}.yaml")
        self._merged: Dict[str, Any] = {**self._base, **self._mode_cfg}

    # ── Convenience accessors ────────────────────────────────────────────────

    def get(self, key: str, default: Any = None) -> Any:
        """Return a top-level config value."""
        return self._merged.get(key, default)

    @property
    def openai_api_key(self) -> str:
        return os.getenv("OPENAI_API_KEY", "")

    @property
    def openai_model(self) -> str:
        return self._merged.get("llm", {}).get("openai_model", "gpt-4o-mini")

    @property
    def local_llm_url(self) -> str:
        return os.getenv("LOCAL_LLM_BASE_URL", "http://localhost:11434")

    @property
    def local_llm_model(self) -> str:
        return os.getenv("LOCAL_LLM_MODEL", self._merged.get("llm", {}).get("local_model", "llama3"))

    @property
    def embedding_model(self) -> str:
        return self._merged.get("retrieval", {}).get("embedding_model", "all-MiniLM-L6-v2")

    @property
    def top_k(self) -> int:
        return int(self._merged.get("retrieval", {}).get("top_k", 10))

    @property
    def chunk_size(self) -> int:
        return int(self._merged.get("retrieval", {}).get("chunk_size", 512))

    @property
    def log_level(self) -> str:
        return os.getenv("LOG_LEVEL", self._merged.get("logging", {}).get("level", "INFO"))

    @property
    def output_dir(self) -> Path:
        return _BASE_DIR.parent / self._merged.get("output_dir", f"aurora/outputs/{self.mode}")

    def as_dict(self) -> Dict[str, Any]:
        """Return the full merged configuration."""
        return dict(self._merged)

    def __repr__(self) -> str:  # pragma: no cover
        return f"Config(mode={self.mode!r})"

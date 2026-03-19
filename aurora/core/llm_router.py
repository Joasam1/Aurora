"""LLM Router – directs prompts to OpenAI or a local LLM endpoint."""
from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

logger = logging.getLogger("aurora.core.llm_router")


class LLMRouter:
    """Route LLM requests to OpenAI Cloud or a local model (e.g. Ollama).

    The routing decision is made based on the active Aurora mode:

    * ``core`` / ``local`` → OpenAI by default, local as fallback.
    * ``nexus``            → OpenAI GPT-4o.
    * explicit ``"local"`` override → always use local endpoint.
    """

    def __init__(self, config: Optional[Any] = None) -> None:
        self.config = config
        self._openai_client: Optional[Any] = None
        self._call_count: int = 0

    # ── Public interface ─────────────────────────────────────────────────────

    def route(self, prompt: str, mode: str = "core") -> str:
        """Dispatch *prompt* to the appropriate LLM backend.

        Args:
            prompt: The text prompt to send.
            mode:   Aurora mode name or ``"local"`` / ``"openai"`` override.

        Returns:
            The LLM's text response.
        """
        self._call_count += 1
        if mode == "local":
            return self.use_local(prompt)
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            logger.warning("OPENAI_API_KEY not set – falling back to local LLM.")
            return self.use_local(prompt)
        return self.use_openai(prompt, mode=mode)

    def use_openai(self, prompt: str, mode: str = "core") -> str:
        """Send *prompt* to OpenAI and return the response text.

        Args:
            prompt: User prompt.
            mode:   Aurora mode (affects model selection).

        Returns:
            Response string from OpenAI.
        """
        try:
            import openai  # type: ignore

            api_key = os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                raise EnvironmentError("OPENAI_API_KEY is not set.")

            model = "gpt-4o" if mode == "nexus" else "gpt-4o-mini"
            if self.config:
                model = getattr(self.config, "openai_model", model)

            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI call failed: %s", exc)
            return f"[OpenAI error: {exc}]"

    def use_local(self, prompt: str) -> str:
        """Send *prompt* to the local LLM endpoint (e.g. Ollama) and return the response.

        Args:
            prompt: User prompt.

        Returns:
            Response string from the local model.
        """
        try:
            import requests  # type: ignore

            base_url = os.getenv("LOCAL_LLM_BASE_URL", "http://localhost:11434")
            model = os.getenv("LOCAL_LLM_MODEL", "llama3")
            if self.config:
                base_url = getattr(self.config, "local_llm_url", base_url)
                model = getattr(self.config, "local_llm_model", model)

            payload = {"model": model, "prompt": prompt, "stream": False}
            resp = requests.post(f"{base_url}/api/generate", json=payload, timeout=120)
            resp.raise_for_status()
            return resp.json().get("response", "")
        except Exception as exc:  # noqa: BLE001
            logger.error("Local LLM call failed: %s", exc)
            return f"[Local LLM error: {exc}]"

    def get_stats(self) -> Dict[str, Any]:
        """Return basic usage statistics."""
        return {"total_calls": self._call_count}

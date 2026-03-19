"""OpenAI API client for Aurora."""
from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger("aurora.api_clients.openai_client")


class OpenAIClient:
    """Thin wrapper around the OpenAI Python SDK."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini") -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.model = model
        self._client: Optional[Any] = None

    def _get_client(self) -> Any:
        if self._client is None:
            import openai  # type: ignore
            self._client = openai.OpenAI(api_key=self.api_key)
        return self._client

    def complete(
        self,
        prompt: str,
        system: str = "You are a helpful academic research assistant.",
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> str:
        """Send a completion request to OpenAI.

        Args:
            prompt:      User message.
            system:      System message.
            temperature: Sampling temperature.
            max_tokens:  Maximum response tokens.

        Returns:
            Response text.
        """
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI completion failed: %s", exc)
            return f"[Error: {exc}]"

    def embed(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """Generate embeddings for a list of texts.

        Args:
            texts: Input strings.
            model: Embedding model name.

        Returns:
            List of embedding vectors.
        """
        try:
            client = self._get_client()
            response = client.embeddings.create(input=texts, model=model)
            return [item.embedding for item in response.data]
        except Exception as exc:  # noqa: BLE001
            logger.error("OpenAI embeddings failed: %s", exc)
            return [[] for _ in texts]

"""Embedding Utilities – generate and compare vector embeddings."""
from __future__ import annotations

import logging
import os
from typing import List, Optional

import numpy as np

logger = logging.getLogger("aurora.utils.embedding_utils")


class EmbeddingUtils:
    """Wrapper around sentence-transformers for generating embeddings."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self._model: Optional[Any] = None

    def _load_model(self) -> None:
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer  # type: ignore

                self._model = SentenceTransformer(self.model_name)
                logger.info("Loaded embedding model: %s", self.model_name)
            except Exception as exc:  # noqa: BLE001
                logger.error("Failed to load embedding model: %s", exc)
                raise

    def embed(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts.

        Args:
            texts: List of input strings.

        Returns:
            2-D numpy array of shape (len(texts), embedding_dim).
        """
        self._load_model()
        return self._model.encode(texts, convert_to_numpy=True, show_progress_bar=False)

    def embed_single(self, text: str) -> np.ndarray:
        """Generate an embedding for a single text string.

        Args:
            text: Input string.

        Returns:
            1-D numpy array.
        """
        return self.embed([text])[0]

    def cosine_similarity(self, vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors.

        Args:
            vec_a: First vector.
            vec_b: Second vector.

        Returns:
            Similarity score in [–1, 1].
        """
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(vec_a, vec_b) / (norm_a * norm_b))

    def top_k_similar(
        self, query: np.ndarray, corpus: np.ndarray, k: int = 5
    ) -> List[int]:
        """Return indices of the *k* most similar corpus vectors to *query*.

        Args:
            query:  1-D query embedding.
            corpus: 2-D matrix of corpus embeddings.
            k:      Number of top results.

        Returns:
            List of integer indices (sorted by descending similarity).
        """
        norms = np.linalg.norm(corpus, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1e-10, norms)
        normalised = corpus / norms
        query_norm = query / max(np.linalg.norm(query), 1e-10)
        scores = normalised @ query_norm
        top_indices = np.argsort(scores)[::-1][:k]
        return top_indices.tolist()


from typing import Any  # noqa: E402 (needed for Optional[Any] above)

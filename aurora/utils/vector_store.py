"""Vector Store – FAISS-backed semantic index for Aurora documents."""
from __future__ import annotations

import logging
import pickle
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger("aurora.utils.vector_store")


class VectorStore:
    """Store and query document embeddings using FAISS."""

    def __init__(self, index_path: str = "aurora/memory/vector_store/index.faiss") -> None:
        self.index_path = Path(index_path)
        self._index: Optional[Any] = None
        self._documents: List[Dict[str, Any]] = []
        self._dim: Optional[int] = None

    # ── Index management ─────────────────────────────────────────────────────

    def _init_index(self, dim: int) -> None:
        try:
            import faiss  # type: ignore

            self._index = faiss.IndexFlatIP(dim)  # Inner-product (cosine after normalisation)
            self._dim = dim
        except ImportError:
            logger.warning("faiss-cpu not installed; using brute-force NumPy fallback.")
            self._index = None
            self._dim = dim

    def add(self, documents: List[Dict[str, Any]], embeddings: np.ndarray) -> None:
        """Add documents and their embeddings to the index.

        Args:
            documents:  List of document metadata dicts.
            embeddings: 2-D array of shape (n, dim).
        """
        if len(documents) != len(embeddings):
            raise ValueError("documents and embeddings must have the same length.")

        if self._dim is None:
            self._init_index(embeddings.shape[1])

        # L2-normalise for cosine similarity
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1e-10, norms)
        normalised = (embeddings / norms).astype(np.float32)

        if self._index is not None:
            self._index.add(normalised)
        else:
            # Store raw for fallback
            if not hasattr(self, "_raw_embeddings"):
                self._raw_embeddings = normalised
            else:
                self._raw_embeddings = np.vstack([self._raw_embeddings, normalised])

        self._documents.extend(documents)
        logger.debug("Added %d documents. Total: %d.", len(documents), len(self._documents))

    def search(self, query_embedding: np.ndarray, top_k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        """Find the *top_k* most similar documents.

        Args:
            query_embedding: 1-D embedding vector.
            top_k:           Number of results.

        Returns:
            List of (document_metadata, score) tuples sorted by descending score.
        """
        if not self._documents:
            return []

        q = query_embedding.astype(np.float32)
        q = q / max(np.linalg.norm(q), 1e-10)
        q = q.reshape(1, -1)

        if self._index is not None:
            scores, indices = self._index.search(q, min(top_k, len(self._documents)))
            return [(self._documents[i], float(s)) for i, s in zip(indices[0], scores[0]) if i >= 0]

        # NumPy fallback
        raw = getattr(self, "_raw_embeddings", None)
        if raw is None:
            return []
        similarities = (raw @ q.T).flatten()
        top_indices = np.argsort(similarities)[::-1][:top_k]
        return [(self._documents[i], float(similarities[i])) for i in top_indices]

    def save(self) -> None:
        """Persist the index and document store to disk."""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path = self.index_path.with_suffix(".pkl")

        if self._index is not None:
            import faiss
            faiss.write_index(self._index, str(self.index_path))
        elif hasattr(self, "_raw_embeddings"):
            np.save(str(self.index_path.with_suffix(".npy")), self._raw_embeddings)

        with open(meta_path, "wb") as fh:
            pickle.dump({"documents": self._documents, "dim": self._dim}, fh)
        logger.info("VectorStore saved → %s", self.index_path)

    def load(self) -> None:
        """Load a previously saved index from disk."""
        meta_path = self.index_path.with_suffix(".pkl")
        if not meta_path.exists():
            logger.debug("No saved VectorStore found at %s.", meta_path)
            return
        with open(meta_path, "rb") as fh:
            meta = pickle.load(fh)
        self._documents = meta.get("documents", [])
        self._dim = meta.get("dim")

        if self.index_path.exists():
            try:
                import faiss
                self._index = faiss.read_index(str(self.index_path))
            except Exception:
                npy = self.index_path.with_suffix(".npy")
                if npy.exists():
                    self._raw_embeddings = np.load(str(npy))
        logger.info("VectorStore loaded (%d documents).", len(self._documents))

    def __len__(self) -> int:
        return len(self._documents)

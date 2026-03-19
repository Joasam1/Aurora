"""Corpus Retriever – retrieves documents from the local vector store."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from aurora.utils.embedding_utils import EmbeddingUtils
from aurora.utils.vector_store import VectorStore

logger = logging.getLogger("aurora.retrieval.corpus_retriever")


class CorpusRetriever:
    """Retrieve semantically similar documents from the local corpus."""

    def __init__(
        self,
        index_path: str = "aurora/memory/vector_store/index.faiss",
        model_name: str = "all-MiniLM-L6-v2",
    ) -> None:
        self.vector_store = VectorStore(index_path=index_path)
        self.embedder = EmbeddingUtils(model_name=model_name)
        self._loaded = False

    def load(self) -> None:
        """Load the FAISS index from disk."""
        self.vector_store.load()
        self._loaded = True

    def index_documents(self, documents: List[Dict[str, Any]]) -> None:
        """Embed and index a list of documents.

        Args:
            documents: List of dicts with at least a ``"text"`` field.
        """
        texts = [d.get("text", d.get("abstract", "")) for d in documents]
        if not any(texts):
            logger.warning("No text content found in documents; skipping indexing.")
            return

        import numpy as np
        embeddings = self.embedder.embed(texts)
        self.vector_store.add(documents, embeddings)
        logger.info("Indexed %d documents.", len(documents))

    def retrieve(self, query: str, top_k: int = 10) -> List[Tuple[Dict[str, Any], float]]:
        """Retrieve the *top_k* most relevant documents for *query*.

        Args:
            query: Natural language search query.
            top_k: Number of results.

        Returns:
            List of (document, score) tuples sorted by descending relevance.
        """
        if not self._loaded:
            self.load()

        query_emb = self.embedder.embed_single(query)
        return self.vector_store.search(query_emb, top_k=top_k)

    def retrieve_documents(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Convenience wrapper returning only document dicts (no scores).

        Args:
            query: Natural language search query.
            top_k: Number of results.

        Returns:
            List of document metadata dicts.
        """
        return [doc for doc, _ in self.retrieve(query, top_k)]

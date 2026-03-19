"""Hybrid Retriever – combines corpus and web retrieval with re-ranking."""
from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from aurora.retrieval.corpus_retriever import CorpusRetriever
from aurora.retrieval.web_retriever import WebRetriever

logger = logging.getLogger("aurora.retrieval.hybrid_retriever")


class HybridRetriever:
    """Merge results from local corpus and web search with reciprocal rank fusion."""

    def __init__(
        self,
        corpus_weight: float = 0.6,
        web_weight: float = 0.4,
        top_k: int = 15,
    ) -> None:
        self.corpus_weight = corpus_weight
        self.web_weight = web_weight
        self.top_k = top_k
        self.corpus = CorpusRetriever()
        self.web = WebRetriever()

    def retrieve(self, query: str, include_web: bool = True) -> List[Dict[str, Any]]:
        """Retrieve and merge results from all sources.

        Args:
            query:       Research query.
            include_web: Whether to include web results.

        Returns:
            Merged and re-ranked list of document dicts.
        """
        corpus_results = self.corpus.retrieve(query, top_k=self.top_k)
        web_results = self.web.retrieve(query) if include_web else []

        merged = self._reciprocal_rank_fusion(corpus_results, web_results)
        return merged[: self.top_k]

    def _reciprocal_rank_fusion(
        self,
        corpus_results: List[Tuple[Dict[str, Any], float]],
        web_results: List[Dict[str, Any]],
        k: int = 60,
    ) -> List[Dict[str, Any]]:
        """Merge ranked lists using Reciprocal Rank Fusion (RRF).

        Args:
            corpus_results: (doc, score) tuples from the vector store.
            web_results:    Raw web result dicts.
            k:              RRF constant (default 60).

        Returns:
            Merged list sorted by descending fused score.
        """
        scores: Dict[str, float] = {}
        docs: Dict[str, Dict[str, Any]] = {}

        for rank, (doc, _) in enumerate(corpus_results, start=1):
            doc_id = doc.get("doi") or doc.get("url") or doc.get("title", str(rank))
            rrf_score = self.corpus_weight / (k + rank)
            scores[doc_id] = scores.get(doc_id, 0.0) + rrf_score
            docs[doc_id] = doc

        for rank, doc in enumerate(web_results, start=1):
            doc_id = doc.get("url") or doc.get("title", f"web_{rank}")
            rrf_score = self.web_weight / (k + rank)
            scores[doc_id] = scores.get(doc_id, 0.0) + rrf_score
            doc.setdefault("source", "web")
            docs[doc_id] = doc

        sorted_ids = sorted(scores, key=scores.get, reverse=True)  # type: ignore[arg-type]
        result = []
        for doc_id in sorted_ids:
            entry = dict(docs[doc_id])
            entry["hybrid_score"] = scores[doc_id]
            result.append(entry)
        return result

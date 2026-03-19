"""Tests for Aurora retrieval components."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from aurora.utils.vector_store import VectorStore
from aurora.utils.text_cleaner import TextCleaner


# ── TextCleaner ───────────────────────────────────────────────────────────────

def test_text_cleaner_normalize_whitespace():
    cleaner = TextCleaner()
    result = cleaner.normalize_whitespace("hello   world\n\n\n\ntest")
    assert "   " not in result
    assert result.count("\n") <= 2


def test_text_cleaner_remove_html_tags():
    cleaner = TextCleaner()
    result = cleaner.remove_html_tags("<p>Hello <b>world</b></p>")
    assert "<" not in result
    assert "Hello" in result


def test_text_cleaner_remove_special_chars():
    cleaner = TextCleaner()
    result = cleaner.remove_special_chars("Hello\x00World\x01!")
    assert "\x00" not in result
    assert "\x01" not in result


def test_text_cleaner_clean_pipeline():
    cleaner = TextCleaner()
    raw = "<p>Hello  <b>world</b>  \\textbf{test}  $x=1$</p>"
    cleaned = cleaner.clean(raw)
    assert "<" not in cleaned
    assert "  " not in cleaned


def test_text_cleaner_remove_stopwords():
    cleaner = TextCleaner()
    result = cleaner.remove_stopwords("the cat sat on the mat", ["the", "on"])
    assert "the" not in result.lower().split()
    assert "cat" in result


def test_text_cleaner_truncate():
    cleaner = TextCleaner()
    text = " ".join(["word"] * 100)
    result = cleaner.truncate(text, max_words=10)
    assert len(result.split()) <= 12  # allow for "…"
    assert "…" in result


# ── VectorStore ───────────────────────────────────────────────────────────────

def test_vector_store_add_and_search(tmp_path):
    store = VectorStore(index_path=str(tmp_path / "test.faiss"))
    docs = [
        {"title": "Paper A", "text": "climate change effects"},
        {"title": "Paper B", "text": "economic growth indicators"},
        {"title": "Paper C", "text": "social media usage patterns"},
    ]
    embeddings = np.random.rand(3, 64).astype(np.float32)
    store.add(docs, embeddings)
    assert len(store) == 3

    query = np.random.rand(64).astype(np.float32)
    results = store.search(query, top_k=2)
    assert len(results) == 2
    assert all(isinstance(score, float) for _, score in results)


def test_vector_store_empty_search():
    store = VectorStore()
    query = np.random.rand(64).astype(np.float32)
    results = store.search(query)
    assert results == []


def test_vector_store_save_load(tmp_path):
    store = VectorStore(index_path=str(tmp_path / "index.faiss"))
    docs = [{"title": "Test", "text": "Sample text"}]
    embeddings = np.random.rand(1, 32).astype(np.float32)
    store.add(docs, embeddings)
    store.save()

    store2 = VectorStore(index_path=str(tmp_path / "index.faiss"))
    store2.load()
    assert len(store2) == 1


# ── CorpusRetriever (mocked embeddings) ───────────────────────────────────────

def test_corpus_retriever_index_and_retrieve(tmp_path):
    from aurora.retrieval.corpus_retriever import CorpusRetriever

    with patch("aurora.utils.embedding_utils.EmbeddingUtils.embed") as mock_embed, \
         patch("aurora.utils.embedding_utils.EmbeddingUtils.embed_single") as mock_single:

        mock_embed.return_value = np.random.rand(2, 64).astype(np.float32)
        mock_single.return_value = np.random.rand(64).astype(np.float32)

        retriever = CorpusRetriever(index_path=str(tmp_path / "corpus.faiss"))
        docs = [
            {"title": "A", "text": "climate change research"},
            {"title": "B", "text": "economic development study"},
        ]
        retriever.index_documents(docs)
        results = retriever.retrieve_documents("climate change", top_k=1)
        assert len(results) == 1

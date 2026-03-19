"""Tests for memory / cache utilities."""
from __future__ import annotations

import time

import pytest

from aurora.utils.cache_manager import CacheManager


# ── CacheManager ─────────────────────────────────────────────────────────────

def test_cache_set_and_get():
    cache = CacheManager(ttl_seconds=60)
    cache.set("key1", {"data": 42})
    value = cache.get("key1")
    assert value == {"data": 42}


def test_cache_miss_returns_none():
    cache = CacheManager()
    assert cache.get("nonexistent") is None


def test_cache_expiry():
    cache = CacheManager(ttl_seconds=1)
    cache.set("expiring_key", "soon_gone")
    time.sleep(1.1)
    assert cache.get("expiring_key") is None


def test_cache_delete():
    cache = CacheManager()
    cache.set("to_delete", "value")
    cache.delete("to_delete")
    assert cache.get("to_delete") is None


def test_cache_clear():
    cache = CacheManager()
    cache.set("a", 1)
    cache.set("b", 2)
    cache.clear()
    assert cache.get("a") is None
    assert cache.get("b") is None


def test_cache_make_key_deterministic():
    cache = CacheManager()
    key1 = cache.make_key("query", "climate", 10)
    key2 = cache.make_key("query", "climate", 10)
    assert key1 == key2


def test_cache_make_key_different_inputs():
    cache = CacheManager()
    key1 = cache.make_key("query", "climate")
    key2 = cache.make_key("query", "economics")
    assert key1 != key2


def test_cache_persist_to_disk(tmp_path):
    cache = CacheManager(ttl_seconds=300, cache_dir=str(tmp_path / "cache"))
    cache.set("persistent_key", {"result": "saved"}, persist=True)

    cache2 = CacheManager(ttl_seconds=300, cache_dir=str(tmp_path / "cache"))
    value = cache2.get("persistent_key")
    assert value == {"result": "saved"}


def test_cache_eviction_on_max_size():
    cache = CacheManager(max_size=3)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)
    cache.set("d", 4)  # should evict oldest
    # At most 3 items remain
    present = sum(1 for k in ["a", "b", "c", "d"] if cache.get(k) is not None)
    assert present <= 3

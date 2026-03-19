"""Cache Manager – TTL-based in-memory and on-disk caching for Aurora."""
from __future__ import annotations

import hashlib
import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, Optional

logger = logging.getLogger("aurora.utils.cache_manager")


class CacheManager:
    """Simple TTL-aware cache backed by memory with optional disk persistence.

    Args:
        ttl_seconds: Time-to-live for cache entries (default 3600 s).
        cache_dir:   Directory for on-disk persistence (default ``aurora/memory/cache``).
        max_size:    Maximum number of in-memory entries before oldest are evicted.
    """

    def __init__(
        self,
        ttl_seconds: int = 3600,
        cache_dir: str = "aurora/memory/cache",
        max_size: int = 1000,
    ) -> None:
        self.ttl_seconds = ttl_seconds
        self.cache_dir = Path(cache_dir)
        self.max_size = max_size
        self._store: Dict[str, Dict[str, Any]] = {}

    # ── Public API ───────────────────────────────────────────────────────────

    def get(self, key: str) -> Optional[Any]:
        """Retrieve a cached value.

        Args:
            key: Cache key.

        Returns:
            Cached value or ``None`` if absent/expired.
        """
        entry = self._store.get(key) or self._load_from_disk(key)
        if entry is None:
            return None
        if self._is_expired(entry):
            self.delete(key)
            return None
        return entry["value"]

    def set(self, key: str, value: Any, ttl: Optional[int] = None, persist: bool = False) -> None:
        """Store a value in the cache.

        Args:
            key:     Cache key.
            value:   Value to store (must be JSON-serialisable if ``persist=True``).
            ttl:     Override the default TTL (seconds).
            persist: If ``True``, also write to disk.
        """
        self._evict_if_full()
        entry = {
            "value": value,
            "expires_at": time.time() + (ttl or self.ttl_seconds),
        }
        self._store[key] = entry
        if persist:
            self._save_to_disk(key, entry)

    def delete(self, key: str) -> None:
        """Remove an entry from the cache."""
        self._store.pop(key, None)
        disk_path = self._disk_path(key)
        if disk_path.exists():
            disk_path.unlink()

    def clear(self) -> None:
        """Remove all in-memory entries."""
        self._store.clear()
        logger.debug("Cache cleared.")

    def make_key(self, *parts: Any) -> str:
        """Generate a deterministic cache key from *parts*.

        Args:
            *parts: Values to hash together.

        Returns:
            Hex-digest key string.
        """
        raw = json.dumps(parts, sort_keys=True, default=str)
        return hashlib.sha256(raw.encode()).hexdigest()

    # ── Internal ─────────────────────────────────────────────────────────────

    def _is_expired(self, entry: Dict[str, Any]) -> bool:
        return time.time() > entry.get("expires_at", 0)

    def _evict_if_full(self) -> None:
        if len(self._store) >= self.max_size:
            oldest = min(self._store, key=lambda k: self._store[k]["expires_at"])
            self._store.pop(oldest, None)

    def _disk_path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def _save_to_disk(self, key: str, entry: Dict[str, Any]) -> None:
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self._disk_path(key), "w", encoding="utf-8") as fh:
                json.dump(entry, fh, default=str)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Disk cache write failed: %s", exc)

    def _load_from_disk(self, key: str) -> Optional[Dict[str, Any]]:
        path = self._disk_path(key)
        if not path.exists():
            return None
        try:
            with open(path, encoding="utf-8") as fh:
                entry = json.load(fh)
            self._store[key] = entry  # warm memory cache
            return entry
        except Exception as exc:  # noqa: BLE001
            logger.warning("Disk cache read failed for %s: %s", key, exc)
            return None

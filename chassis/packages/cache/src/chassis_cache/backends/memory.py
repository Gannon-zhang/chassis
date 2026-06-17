from __future__ import annotations

import time


class InMemoryBackend:
    """Dict-based cache backend with per-key TTL tracking.

    Suitable for testing and single-process use. Not shared between processes.
    """

    def __init__(self) -> None:
        self._store: dict[str, bytes] = {}
        self._expiry: dict[str, float] = {}

    async def get(self, key: str) -> bytes | None:
        """Retrieve a value, checking TTL expiry."""
        if key not in self._store:
            return None
        expiry: float | None = self._expiry.get(key)
        if expiry is not None and time.monotonic() >= expiry:
            del self._store[key]
            del self._expiry[key]
            return None
        return self._store[key]

    async def set(self, key: str, value: bytes, ttl: int | None = None) -> None:
        """Store a value. If ttl is 0, the key expires immediately."""
        self._store[key] = value
        if ttl is not None:
            self._expiry[key] = time.monotonic() + ttl
        else:
            self._expiry.pop(key, None)

    async def delete(self, key: str) -> bool:
        """Remove a key. Returns True if it existed."""
        existed: bool = key in self._store
        self._store.pop(key, None)
        self._expiry.pop(key, None)
        return existed

    async def exists(self, key: str) -> bool:
        """Check if a key exists and has not expired."""
        if key not in self._store:
            return False
        expiry: float | None = self._expiry.get(key)
        return expiry is None or time.monotonic() < expiry

    async def flush(self) -> None:
        """Remove all cached data."""
        self._store.clear()
        self._expiry.clear()

from __future__ import annotations

from typing import Protocol


class CacheBackend(Protocol):
    """Protocol for pluggable cache backends.

    Implementations: InMemoryBackend, RedisBackend, or custom.
    """

    async def get(self, key: str) -> bytes | None:
        """Retrieve a cached value. Returns None if not found or expired."""
        ...

    async def set(self, key: str, value: bytes, ttl: int | None = None) -> None:
        """Store a value with an optional TTL in seconds."""
        ...

    async def delete(self, key: str) -> bool:
        """Remove a key. Returns True if it existed."""
        ...

    async def exists(self, key: str) -> bool:
        """Check if a key exists and has not expired."""
        ...

    async def flush(self) -> None:
        """Remove all cached data."""
        ...

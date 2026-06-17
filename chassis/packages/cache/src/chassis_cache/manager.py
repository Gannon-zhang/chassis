from __future__ import annotations

from chassis_cache.protocols import CacheBackend


class CacheManager:
    """Namespace-scoped cache operations backed by any CacheBackend.

    All keys are stored as ``{namespace}:{suffix}`` in the backend.
    """

    def __init__(self, backend: CacheBackend) -> None:
        self._backend: CacheBackend = backend

    def _build_key(self, namespace: str, suffix: str) -> str:
        return f"{namespace}:{suffix}"

    async def get(self, namespace: str, suffix: str) -> bytes | None:
        """Retrieve a value from a namespace."""
        return await self._backend.get(self._build_key(namespace, suffix))

    async def set(self, namespace: str, suffix: str, value: bytes, ttl: int | None = None) -> None:
        """Store a value in a namespace."""
        await self._backend.set(self._build_key(namespace, suffix), value, ttl)

    async def delete(self, namespace: str, suffix: str) -> bool:
        """Remove a key from a namespace. Returns True if it existed."""
        return await self._backend.delete(self._build_key(namespace, suffix))

    async def exists(self, namespace: str, suffix: str) -> bool:
        """Check if a key exists in a namespace."""
        return await self._backend.exists(self._build_key(namespace, suffix))

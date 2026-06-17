from __future__ import annotations

import pytest
from chassis_cache.backends.memory import InMemoryBackend
from chassis_cache.manager import CacheManager


@pytest.fixture
def manager() -> CacheManager:
    backend: InMemoryBackend = InMemoryBackend()
    return CacheManager(backend)


class TestCacheManager:
    @pytest.mark.asyncio
    async def test_set_and_get_within_namespace(self, manager: CacheManager) -> None:
        await manager.set("users", "profile:42", b"data", ttl=60)
        result: bytes | None = await manager.get("users", "profile:42")
        assert result == b"data"

    @pytest.mark.asyncio
    async def test_namespaces_are_isolated(self, manager: CacheManager) -> None:
        await manager.set("users", "key1", b"user_data")
        await manager.set("orders", "key1", b"order_data")
        assert await manager.get("users", "key1") == b"user_data"
        assert await manager.get("orders", "key1") == b"order_data"

    @pytest.mark.asyncio
    async def test_delete_within_namespace(self, manager: CacheManager) -> None:
        await manager.set("users", "key1", b"data")
        deleted: bool = await manager.delete("users", "key1")
        assert deleted is True
        assert await manager.exists("users", "key1") is False

    @pytest.mark.asyncio
    async def test_exists_within_namespace(self, manager: CacheManager) -> None:
        await manager.set("users", "key1", b"data")
        assert await manager.exists("users", "key1") is True
        assert await manager.exists("users", "missing") is False

    @pytest.mark.asyncio
    async def test_get_non_existent(self, manager: CacheManager) -> None:
        result: bytes | None = await manager.get("users", "missing")
        assert result is None

    @pytest.mark.asyncio
    async def test_composite_key_format(self, manager: CacheManager) -> None:
        """CacheManager prepends namespace to key: {namespace}:{suffix}."""
        await manager.set("users", "42", b"data")
        # Verify via the backend directly
        assert await manager._backend.exists("users:42") is True

from __future__ import annotations

import pytest
from chassis_cache.backends.memory import InMemoryBackend
from chassis_cache.protocols import CacheBackend


class TestCacheBackendProtocol:
    def test_structural_subtyping(self) -> None:
        """InMemoryBackend satisfies CacheBackend Protocol without inheritance."""
        backend: CacheBackend = InMemoryBackend()
        assert backend is not None


class TestInMemoryBackend:
    @pytest.fixture
    def backend(self) -> InMemoryBackend:
        b: InMemoryBackend = InMemoryBackend()
        return b

    @pytest.mark.asyncio
    async def test_set_and_get(self, backend: InMemoryBackend) -> None:
        await backend.set("key1", b"hello", ttl=60)
        result: bytes | None = await backend.get("key1")
        assert result == b"hello"

    @pytest.mark.asyncio
    async def test_get_non_existent(self, backend: InMemoryBackend) -> None:
        result: bytes | None = await backend.get("missing")
        assert result is None

    @pytest.mark.asyncio
    async def test_exists(self, backend: InMemoryBackend) -> None:
        await backend.set("key1", b"data")
        assert await backend.exists("key1") is True
        assert await backend.exists("missing") is False

    @pytest.mark.asyncio
    async def test_delete_existing(self, backend: InMemoryBackend) -> None:
        await backend.set("key1", b"data")
        deleted: bool = await backend.delete("key1")
        assert deleted is True
        assert await backend.exists("key1") is False

    @pytest.mark.asyncio
    async def test_delete_non_existent(self, backend: InMemoryBackend) -> None:
        deleted: bool = await backend.delete("missing")
        assert deleted is False

    @pytest.mark.asyncio
    async def test_flush_clears_all(self, backend: InMemoryBackend) -> None:
        await backend.set("a", b"1")
        await backend.set("b", b"2")
        await backend.flush()
        assert await backend.exists("a") is False
        assert await backend.exists("b") is False

    @pytest.mark.asyncio
    async def test_ttl_expiry(self, backend: InMemoryBackend) -> None:
        await backend.set("key", b"val", ttl=0)  # immediate expiry
        result: bytes | None = await backend.get("key")
        assert result is None

    @pytest.mark.asyncio
    async def test_overwrite_existing_key(self, backend: InMemoryBackend) -> None:
        await backend.set("key", b"old")
        await backend.set("key", b"new")
        result: bytes | None = await backend.get("key")
        assert result == b"new"

    @pytest.mark.asyncio
    async def test_set_without_ttl(self, backend: InMemoryBackend) -> None:
        await backend.set("key", b"persistent", ttl=None)
        result: bytes | None = await backend.get("key")
        assert result == b"persistent"

    @pytest.mark.asyncio
    async def test_multiple_keys_independent(self, backend: InMemoryBackend) -> None:
        await backend.set("a", b"1")
        await backend.set("b", b"2")
        assert await backend.get("a") == b"1"
        assert await backend.get("b") == b"2"
        await backend.delete("a")
        assert await backend.get("a") is None
        assert await backend.get("b") == b"2"

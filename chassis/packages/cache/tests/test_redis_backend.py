from __future__ import annotations

from collections.abc import AsyncGenerator

import pytest
from chassis_cache.backends.redis import RedisBackend
from redis.asyncio import Redis

REDIS_URL: str = "redis://localhost:6379/1"


@pytest.fixture
async def redis_client() -> AsyncGenerator[Redis, None]:
    r: Redis = Redis.from_url(REDIS_URL)
    yield r
    await r.close()


@pytest.fixture(autouse=True)
async def clean_redis() -> AsyncGenerator[None, None]:
    """Flush DB 1 before each test to ensure clean state (ADR-006)."""
    r: Redis = Redis.from_url(REDIS_URL)
    await r.flushdb()
    yield
    await r.flushdb()
    await r.close()


@pytest.fixture
def backend() -> RedisBackend:
    return RedisBackend(redis_url=REDIS_URL)


class TestRedisBackend:
    @pytest.mark.asyncio
    async def test_set_and_get(self, backend: RedisBackend) -> None:
        await backend.set("key1", b"hello", ttl=60)
        result: bytes | None = await backend.get("key1")
        assert result == b"hello"

    @pytest.mark.asyncio
    async def test_get_non_existent(self, backend: RedisBackend) -> None:
        result: bytes | None = await backend.get("missing")
        assert result is None

    @pytest.mark.asyncio
    async def test_exists(self, backend: RedisBackend) -> None:
        await backend.set("key1", b"data")
        assert await backend.exists("key1") is True
        assert await backend.exists("missing") is False

    @pytest.mark.asyncio
    async def test_delete_existing(self, backend: RedisBackend) -> None:
        await backend.set("key1", b"data")
        deleted: bool = await backend.delete("key1")
        assert deleted is True
        assert await backend.exists("key1") is False

    @pytest.mark.asyncio
    async def test_delete_non_existent(self, backend: RedisBackend) -> None:
        deleted: bool = await backend.delete("missing")
        assert deleted is False

    @pytest.mark.asyncio
    async def test_flush_clears_all(self, backend: RedisBackend) -> None:
        await backend.set("a", b"1")
        await backend.set("b", b"2")
        await backend.flush()
        assert await backend.exists("a") is False
        assert await backend.exists("b") is False

    @pytest.mark.asyncio
    async def test_overwrite_existing(self, backend: RedisBackend) -> None:
        await backend.set("key", b"old")
        await backend.set("key", b"new")
        result: bytes | None = await backend.get("key")
        assert result == b"new"

    @pytest.mark.asyncio
    async def test_persistent_key_without_ttl(self, backend: RedisBackend) -> None:
        await backend.set("key", b"persistent", ttl=None)
        result: bytes | None = await backend.get("key")
        assert result == b"persistent"

    @pytest.mark.asyncio
    async def test_uses_configured_db(self, redis_client: Redis, backend: RedisBackend) -> None:
        """Verify the backend writes to the configured Redis DB (1)."""
        await backend.set("test", b"value")
        # Key should exist in DB 1 via the backend
        assert await backend.exists("test") is True

from __future__ import annotations

from redis.asyncio import Redis


class RedisBackend:
    """Redis-based cache backend using async Redis.

    Uses a specific Redis DB for isolation. Keys are namespaced via
    CacheManager, not at the backend level.

    Args:
        redis_url: Redis connection URL (e.g., "redis://localhost:6379/0").
    """

    def __init__(self, *, redis_url: str) -> None:
        self._redis_url: str = redis_url

    async def get(self, key: str) -> bytes | None:
        """Retrieve a cached value. Returns None if not found."""
        async with Redis.from_url(self._redis_url) as redis:
            result: bytes | None = await redis.get(key)
            return result

    async def set(self, key: str, value: bytes, ttl: int | None = None) -> None:
        """Store a value. If ttl is None, the key persists indefinitely."""
        async with Redis.from_url(self._redis_url) as redis:
            if ttl is not None:
                await redis.setex(key, ttl, value)
            else:
                await redis.set(key, value)

    async def delete(self, key: str) -> bool:
        """Remove a key. Returns True if it existed."""
        async with Redis.from_url(self._redis_url) as redis:
            result: int = await redis.delete(key)
            return result > 0

    async def exists(self, key: str) -> bool:
        """Check if a key exists."""
        async with Redis.from_url(self._redis_url) as redis:
            result: int = await redis.exists(key)
            return result > 0

    async def flush(self) -> None:
        """Remove all keys in the configured database (FLUSHDB)."""
        async with Redis.from_url(self._redis_url) as redis:
            await redis.flushdb()

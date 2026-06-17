from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis

from chassis_core.config import ChassisConfig
from chassis_core.exceptions import ChassisException


async def get_redis(
    _config: ChassisConfig | None = None,
) -> AsyncGenerator[Redis, None]:
    """Async generator that yields a Redis connection, closes it after the request.

    Reads Redis URL from ChassisConfig (environment variables).
    For testing, pass a ChassisConfig explicitly.
    """
    config: ChassisConfig = _config if _config is not None else ChassisConfig()

    if config.redis_url is None:
        raise ChassisException(
            code="REDIS_NOT_CONFIGURED",
            message="Redis is not configured. Set CHASSIS_REDIS_URL environment variable.",
        )

    try:
        redis: Redis = Redis.from_url(config.redis_url)
        # Verify connectivity immediately so errors surface during DI resolution
        await redis.ping()
    except Exception as err:
        raise ChassisException(
            code="REDIS_UNAVAILABLE",
            message=f"Failed to connect to Redis at {config.redis_url}",
        ) from err

    try:
        yield redis
    finally:
        await redis.aclose()


RedisDep: Annotated[Redis, Depends(get_redis)] = Annotated[Redis, Depends(get_redis)]
"""FastAPI dependency that injects a Redis connection.

Usage:
    @app.get("/endpoint")
    async def endpoint(redis: RedisDep) -> dict[str, str]:
        await redis.ping()
        return {"status": "ok"}
"""

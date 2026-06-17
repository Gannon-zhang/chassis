from __future__ import annotations

from chassis_core.config import ChassisConfig

from chassis_cache.backends.memory import InMemoryBackend
from chassis_cache.backends.redis import RedisBackend
from chassis_cache.manager import CacheManager


def setup_cache(config: ChassisConfig | None = None) -> CacheManager:
    """Create a CacheManager with the appropriate backend.

    Uses RedisBackend if redis_url is configured, otherwise falls back
    to InMemoryBackend.

    Args:
        config: ChassisConfig. If None, reads from environment.

    Returns:
        CacheManager configured with the best available backend.
    """
    if config is None:
        config = ChassisConfig()

    if config.redis_url is not None:
        backend: RedisBackend = RedisBackend(redis_url=config.redis_url)
        return CacheManager(backend)

    return CacheManager(InMemoryBackend())

from __future__ import annotations

import functools
import inspect
from collections.abc import Awaitable, Callable
from typing import TypeVar

from chassis_cache.manager import CacheManager

F = TypeVar("F", bound=Callable[..., Awaitable[object]])


def cached(
    *,
    ttl: int,
    namespace: str,
    manager: CacheManager,
    key: str | None = None,
) -> Callable[[F], F]:
    """Cache the return value of an async function.

    Args:
        ttl: Time-to-live in seconds.
        namespace: Cache namespace for key isolation.
        manager: CacheManager instance.
        key: Optional format string for the cache key suffix.
             Uses function parameter names (e.g., "user:{user_id}").
             If not provided, defaults to ``{func_name}:{arg1}:{arg2}``.
    """

    def decorator(func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: object, **kwargs: object) -> object:
            # Build cache key suffix
            sig: inspect.Signature = inspect.signature(func)
            bound: inspect.BoundArguments = sig.bind(*args, **kwargs)
            bound.apply_defaults()

            if key is not None:
                suffix: str = key.format(**bound.arguments)
            else:
                parts: list[str] = [func.__name__]
                parts.extend(str(v) for v in bound.arguments.values())
                suffix = ":".join(parts)

            # Check cache
            cached_value: bytes | None = await manager.get(namespace, suffix)
            if cached_value is not None:
                import json

                return json.loads(cached_value)

            # Compute and cache
            result: object = await func(*args, **kwargs)
            import json

            await manager.set(namespace, suffix, json.dumps(result).encode(), ttl=ttl)
            return result

        return wrapper  # type: ignore[return-value]

    return decorator


def invalidates_on(
    *,
    namespace: str,
    manager: CacheManager,
    key: str,
) -> Callable[[F], F]:
    """Invalidate cache entries after a successful async function execution.

    Args:
        namespace: Cache namespace to invalidate in.
        manager: CacheManager instance.
        key: Format string for the cache key to delete.
             Uses function parameter names (e.g., "user:{user_id}").
    """

    def decorator(func: F) -> F:
        @functools.wraps(func)
        async def wrapper(*args: object, **kwargs: object) -> object:
            result: object = await func(*args, **kwargs)

            # Only invalidate on success
            sig: inspect.Signature = inspect.signature(func)
            bound: inspect.BoundArguments = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            suffix: str = key.format(**bound.arguments)

            await manager.delete(namespace, suffix)
            return result

        return wrapper  # type: ignore[return-value]

    return decorator

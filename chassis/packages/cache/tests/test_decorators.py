from __future__ import annotations

import pytest
from chassis_cache.backends.memory import InMemoryBackend
from chassis_cache.decorators import cached, invalidates_on
from chassis_cache.manager import CacheManager


@pytest.fixture
def manager() -> CacheManager:
    backend: InMemoryBackend = InMemoryBackend()
    return CacheManager(backend)


class TestCachedDecorator:
    @pytest.mark.asyncio
    async def test_first_call_computes_and_caches(self, manager: CacheManager) -> None:
        call_count: list[int] = [0]

        @cached(ttl=60, namespace="test", manager=manager)
        async def get_value(x: str) -> str:
            call_count[0] += 1
            return f"value-{x}"

        result1: str = await get_value("abc")
        assert result1 == "value-abc"
        assert call_count[0] == 1

    @pytest.mark.asyncio
    async def test_second_call_returns_cached(self, manager: CacheManager) -> None:
        call_count: list[int] = [0]

        @cached(ttl=60, namespace="test", manager=manager)
        async def get_value(x: str) -> str:
            call_count[0] += 1
            return f"value-{x}"

        await get_value("abc")
        result2: str = await get_value("abc")
        assert result2 == "value-abc"
        assert call_count[0] == 1  # Still 1, cached

    @pytest.mark.asyncio
    async def test_different_args_different_keys(self, manager: CacheManager) -> None:
        call_count: list[int] = [0]

        @cached(ttl=60, namespace="test", manager=manager)
        async def get_value(x: str) -> str:
            call_count[0] += 1
            return f"value-{x}"

        await get_value("a")
        await get_value("b")
        assert call_count[0] == 2  # Different keys, both computed

    @pytest.mark.asyncio
    async def test_custom_key_format(self, manager: CacheManager) -> None:
        call_count: list[int] = [0]

        @cached(ttl=60, namespace="users", manager=manager, key="user:{user_id}")
        async def get_user(user_id: str) -> str:
            call_count[0] += 1
            return f"user-{user_id}"

        await get_user("42")
        # Verify the key exists in the namespace
        assert await manager.exists("users", "user:42") is True


class TestInvalidatesOnDecorator:
    @pytest.mark.asyncio
    async def test_invalidates_after_success(self, manager: CacheManager) -> None:
        get_count: list[int] = [0]
        update_count: list[int] = [0]

        @cached(ttl=300, namespace="users", manager=manager, key="user:{user_id}")
        async def get_user(user_id: str) -> str:
            get_count[0] += 1
            return f"user-{user_id}"

        @invalidates_on(namespace="users", manager=manager, key="user:{user_id}")
        async def update_user(user_id: str, name: str) -> str:
            update_count[0] += 1
            return name

        # Cache a value
        await get_user("42")
        assert get_count[0] == 1

        # Update should invalidate
        await update_user("42", "new-name")
        assert update_count[0] == 1

        # Get again - should recompute
        await get_user("42")
        assert get_count[0] == 2  # Recomputed

    @pytest.mark.asyncio
    async def test_no_invalidation_on_error(self, manager: CacheManager) -> None:
        get_count: list[int] = [0]

        @cached(ttl=300, namespace="test", manager=manager)
        async def get_data(key: str) -> str:
            get_count[0] += 1
            return f"data-{key}"

        @invalidates_on(namespace="test", manager=manager, key="data:{key}")
        async def failing_update(key: str) -> str:
            msg: str = "intentional error"
            raise ValueError(msg)

        await get_data("abc")
        assert get_count[0] == 1

        # Failing update should NOT invalidate
        with pytest.raises(ValueError):
            await failing_update("abc")

        # Cache should still be valid
        await get_data("abc")
        assert get_count[0] == 1  # Still cached


class TestSetupCache:
    def test_setup_cache_with_redis_url(self) -> None:
        from chassis_cache.setup import setup_cache
        from chassis_core.config import ChassisConfig

        config: ChassisConfig = ChassisConfig(redis_url="redis://localhost:6379/0")
        manager: CacheManager = setup_cache(config)
        assert manager is not None

    def test_setup_cache_falls_back_to_inmemory(self) -> None:
        from chassis_cache.setup import setup_cache
        from chassis_core.config import ChassisConfig

        config: ChassisConfig = ChassisConfig(redis_url=None)
        manager: CacheManager = setup_cache(config)
        assert manager is not None
        # Internal backend should be InMemoryBackend
        assert isinstance(manager._backend, InMemoryBackend)

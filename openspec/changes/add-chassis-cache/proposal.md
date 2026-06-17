## Why

Business projects need caching for query results, computed values, and external
API responses. Without a unified caching layer, each project reinvents TTL
management, cache key generation, and invalidation logic. `chassis-cache`
provides decorator-based caching with auto-invalidation — when a resource
is updated, related cache entries are evicted automatically.

## What Changes

- **New package**: `chassis-cache` — depends on `chassis-core`
- **New capability**: `CacheBackend` Protocol — pluggable storage (Redis, in-memory)
- **New capability**: `@cached` decorator — caches async function results with TTL
- **New capability**: `@invalidates_on` decorator — evicts cache entries when
  decorated functions succeed (e.g., after update/delete)
- **New capability**: `CacheManager` — namespace-based cache key management
- **New capability**: `setup_cache()` — configures cache from `ChassisConfig`
- **New capability**: Built-in `RedisBackend` and `InMemoryBackend`

## Capabilities

### New Capabilities

- `cache-backend-protocol`: `CacheBackend` Protocol with async `get`, `set`, `delete`,
  `exists`, `flush` methods. Pluggable — Redis, in-memory, or custom.
- `cache-decorators`: `@cached(ttl=300, namespace="users")` caches async function
  return values. `@invalidates_on(namespace="users", key="user:{id}")` evicts
  matching cache entries after successful function execution.
- `cache-manager`: `CacheManager` with namespace-scoped key generation, TTL
  management, and pattern-based invalidation. Backed by any `CacheBackend`.
- `cache-backends`: Built-in `RedisBackend` (real Redis, async) and
  `InMemoryBackend` (dict-based, for testing/single-process use).

### Modified Capabilities

None.

## Impact

- Creates `chassis/packages/cache/src/chassis_cache/` with `protocols.py`,
  `manager.py`, `decorators.py`, `backends/redis.py`, `backends/memory.py`
- Depends on: `chassis-core`
- Tests use real Redis per ADR-006, with `FLUSHDB` after each test

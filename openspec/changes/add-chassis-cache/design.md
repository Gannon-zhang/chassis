## Context

`chassis-cache` provides decorator-based caching with automatic invalidation.
It depends on `chassis-core` and optionally `redis` for the Redis backend.

Constraints:
- Protocol-based backends (ADR-004)
- Real Redis in tests (ADR-006), with per-test FLUSHDB
- Absolute strong typing (ADR-007)
- Decorators work with async functions only

## Goals / Non-Goals

**Goals:**
- `CacheBackend` Protocol: get, set, delete, exists, flush
- `@cached(ttl, namespace)`: caches async function results
- `@invalidates_on(namespace, key_pattern)`: evicts after mutation
- `CacheManager`: namespace-scoped key operations
- `RedisBackend`, `InMemoryBackend`: built-in implementations
- Cache key format: `{namespace}:{key_suffix}`

**Non-Goals:**
- Distributed cache coordination
- Cache warming/stampede protection
- Compression or serialization beyond JSON
- Sync function support (async only)

## Decisions

### Decision 1: Decorator-based API

```python
@cached(ttl=300, namespace="users")
async def get_user(user_id: str) -> User:
    ...

@invalidates_on(namespace="users", key="user:{user_id}")
async def update_user(user_id: str, data: dict) -> User:
    ...
```

**Rationale**: Decorators are the standard Python pattern for cross-cutting
concerns. Spring's `@Cacheable`/`@CacheEvict` and FastAPI's `@lru_cache`
use the same approach. Business code is clean and intention-revealing.

### Decision 2: Key derivation from function args

`@cached` derives cache keys from function arguments by default: `{func_name}:{arg1}:{arg2}:...`. 
A custom `key` parameter overrides this with a format string using arg names:
`key="user:{user_id}"`.

### Decision 3: Invalidation is pattern-based

`@invalidates_on(key="user:{user_id}")` formats the key with function args
and deletes the exact key. For broader invalidation, the backend supports
pattern matching (Redis: `SCAN` + `DEL`; InMemory: prefix match).

### Decision 4: Namespace isolation

All cache keys are prefixed with `{namespace}:`. Namespaces prevent key
collisions between different parts of the application. `CacheManager.flush_namespace("users")` 
clears all keys in a namespace.

## Risks / Trade-offs

- [Risk] Decorator-based invalidation couples cache logic to function signatures
  → Mitigation: `key` parameter is explicit. Business controls key format.
- [Risk] Redis unavailability breaks `@cached` decorated functions
  → Mitigation: `CacheBackend` implementations can fall back to no-op.
  `InMemoryBackend` available as a local fallback.
- [Risk] Cache stampede on cold start
  → Mitigation: Not in v1 scope. Document as known limitation.

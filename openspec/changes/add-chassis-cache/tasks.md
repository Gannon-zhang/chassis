## 1. CacheBackend Protocol + InMemoryBackend

- [ ] 1.1 Write tests for CacheBackend Protocol — structural subtyping (RED)
- [ ] 1.2 Implement CacheBackend Protocol in `protocols.py` (GREEN)
- [ ] 1.3 Write tests for InMemoryBackend — get, set (with TTL), delete, exists, flush (RED)
- [ ] 1.4 Implement InMemoryBackend in `backends/memory.py` (GREEN)

## 2. RedisBackend

- [ ] 2.1 Write tests for RedisBackend — get, set, delete, exists, flush (RED)
- [ ] 2.2 Write tests for RedisBackend — TTL, prefix, edge cases (RED)
- [ ] 2.3 Implement RedisBackend in `backends/redis.py` (GREEN)

## 3. CacheManager

- [ ] 3.1 Write tests for CacheManager — namespace-scoped get/set/delete/exists (RED)
- [ ] 3.2 Write tests for flush_namespace — count, isolation (RED)
- [ ] 3.3 Implement CacheManager in `manager.py` (GREEN)

## 4. Decorators + setup_cache

- [ ] 4.1 Write tests for @cached — first call computes, second returns cached, TTL expiry (RED)
- [ ] 4.2 Write tests for @cached — custom key format, default key derivation (RED)
- [ ] 4.3 Write tests for @invalidates_on — evicts after success, no eviction on error (RED)
- [ ] 4.4 Implement @cached and @invalidates_on in `decorators.py` (GREEN)
- [ ] 4.5 Write tests for setup_cache — Redis URL, fallback to InMemory (RED)
- [ ] 4.6 Implement setup_cache in `setup.py` (GREEN)

## 5. Integration verification

- [ ] 5.1 Run full test suite — all pass, coverage >= 90%
- [ ] 5.2 Run ruff check and ruff format — all pass
- [ ] 5.3 Run pyright strict mode — no errors

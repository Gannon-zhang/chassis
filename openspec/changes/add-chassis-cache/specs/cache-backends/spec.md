## ADDED Requirements

### Requirement: InMemoryBackend provides dict-based storage

The system SHALL provide `InMemoryBackend` implementing `CacheBackend` using
an in-memory dict with per-key TTL tracking.

#### Scenario: Set and get in memory

- **WHEN** `backend.set("key", b"val", ttl=60)` is called
- **THEN** `backend.get("key")` returns `b"val"`

#### Scenario: TTL expiration in memory

- **WHEN** a key is set with `ttl=0` and then retrieved
- **THEN** the key has expired and `get` returns `None`

### Requirement: RedisBackend provides Redis-based storage

The system SHALL provide `RedisBackend` implementing `CacheBackend` using
async Redis with key prefixing.

#### Scenario: Set and get from Redis

- **WHEN** `backend.set("key", b"val", ttl=60)` is called
- **THEN** `backend.get("key")` returns `b"val"`

#### Scenario: Flush clears Redis database

- **WHEN** `backend.flush()` is called
- **THEN** the Redis database is empty (`FLUSHDB`)

### Requirement: setup_cache configures cache from ChassisConfig

The system SHALL provide `setup_cache(config: ChassisConfig | None = None) -> CacheManager`
that creates a `CacheManager` with the appropriate backend.

#### Scenario: setup_cache with Redis URL

- **WHEN** `ChassisConfig(redis_url="redis://localhost:6379/0")` is configured
- **THEN** `setup_cache()` returns a `CacheManager` backed by `RedisBackend`

#### Scenario: setup_cache falls back to InMemory when no Redis

- **WHEN** `ChassisConfig(redis_url=None)` is configured
- **THEN** `setup_cache()` returns a `CacheManager` backed by `InMemoryBackend`

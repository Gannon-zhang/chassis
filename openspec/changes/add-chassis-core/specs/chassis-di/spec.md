## ADDED Requirements

### Requirement: RedisDep provides typed Redis dependency

The system SHALL provide `get_redis` — an async generator that creates a Redis
connection, yields it, and closes it after the request. The system SHALL provide
`RedisDep` as `Annotated[Redis, Depends(get_redis)]`.

#### Scenario: RedisDep yields a connected Redis client

- **WHEN** a FastAPI route uses `redis: RedisDep` as a parameter
- **THEN** `redis` is a connected `redis.Redis` instance ready for commands

#### Scenario: Redis connection is closed after request

- **WHEN** a request using `RedisDep` completes
- **THEN** the Redis connection is closed (returned to pool or disconnected)

#### Scenario: RedisDep raises when Redis is unavailable

- **WHEN** Redis is not running and a route uses `RedisDep`
- **THEN** a `ChassisException` with code `"REDIS_UNAVAILABLE"` is raised

### Requirement: get_redis reads URL from ChassisConfig

The system SHALL read the Redis connection URL from `ChassisConfig().redis_url`.

#### Scenario: Redis connection uses configured URL

- **WHEN** `ChassisConfig(redis_url="redis://localhost:6379/0")` is used
- **THEN** `get_redis` connects to `redis://localhost:6379/0`

#### Scenario: RedisDep is None when redis_url is not configured

- **WHEN** `ChassisConfig(redis_url=None)` is used (no Redis configured)
- **THEN** `get_redis` raises `ChassisException` with code `"REDIS_NOT_CONFIGURED"`

### Requirement: Dependency injection uses Annotated pattern

The system SHALL follow FastAPI's recommended `Annotated[Type, Depends(callable)]`
pattern for all dependency aliases. This pattern SHALL be documented in docstrings.

#### Scenario: Type alias is compatible with FastAPI Depends

- **WHEN** a route uses `redis: RedisDep`
- **THEN** FastAPI correctly resolves the dependency without additional configuration

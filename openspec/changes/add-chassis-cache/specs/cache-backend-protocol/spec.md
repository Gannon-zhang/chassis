## ADDED Requirements

### Requirement: CacheBackend Protocol defines async cache operations

The system SHALL provide a `CacheBackend` Protocol with async methods:
`get(key) -> bytes | None`, `set(key, value, ttl) -> None`,
`delete(key) -> bool`, `exists(key) -> bool`, `flush() -> None`.

#### Scenario: Backend implements all methods

- **WHEN** a class implements all five CacheBackend methods
- **THEN** it satisfies the Protocol without explicit inheritance

### Requirement: get retrieves a cached value

The system SHALL provide `get(key: str) -> bytes | None` that returns the
cached bytes or None if the key does not exist or has expired.

#### Scenario: Get existing key

- **WHEN** a value was previously set with `set("mykey", b"hello", ttl=60)`
- **THEN** `get("mykey")` returns `b"hello"`

#### Scenario: Get non-existent key

- **WHEN** no value was set for "missing"
- **THEN** `get("missing")` returns `None`

### Requirement: set stores a value with TTL

The system SHALL provide `set(key: str, value: bytes, ttl: int | None) -> None`
that stores a value with an optional TTL in seconds.

#### Scenario: Set with TTL

- **WHEN** `set("key", b"data", ttl=60)` is called
- **THEN** `get("key")` returns `b"data"` for 60 seconds

### Requirement: delete removes a key

The system SHALL provide `delete(key: str) -> bool` that removes a key.
Returns True if the key existed, False otherwise.

#### Scenario: Delete existing key

- **WHEN** `delete("existing_key")` is called
- **THEN** returns `True` and `exists("existing_key")` returns `False`

### Requirement: flush clears all data

The system SHALL provide `flush() -> None` that removes all cached data.

#### Scenario: Flush clears everything

- **WHEN** `flush()` is called after setting multiple keys
- **THEN** `exists(any_key)` returns `False` for all previously set keys

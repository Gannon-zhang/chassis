## ADDED Requirements

### Requirement: CacheManager provides namespace-scoped operations

The system SHALL provide `CacheManager` initialized with a `CacheBackend` that
offers `get`, `set`, `delete`, `exists`, and `flush_namespace`.

#### Scenario: Set and get within namespace

- **WHEN** `manager.set("users", "user:123", b"data", ttl=60)` is called
- **THEN** `manager.get("users", "user:123")` returns `b"data"`

#### Scenario: Delete within namespace

- **WHEN** `manager.delete("users", "user:123")` is called
- **THEN** the key is removed from the "users" namespace

### Requirement: CacheManager builds composite keys

The system SHALL prepend the namespace to cache keys: `{namespace}:{suffix}`.

#### Scenario: Composite key

- **WHEN** `manager.set("users", "profile:42", b"data")` is called
- **THEN** the actual key stored in the backend is `"users:profile:42"`

### Requirement: flush_namespace clears all keys in a namespace

The system SHALL provide `flush_namespace(namespace) -> int` that removes all
keys matching the namespace prefix and returns the count of deleted keys.

#### Scenario: Flush namespace

- **WHEN** 5 keys exist in the "users" namespace and `flush_namespace("users")` is called
- **THEN** all 5 keys are removed and the method returns 5

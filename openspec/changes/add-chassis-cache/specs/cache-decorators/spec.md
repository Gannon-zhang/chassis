## ADDED Requirements

### Requirement: @cached caches async function results

The system SHALL provide a `@cached(ttl=300, namespace="default", key=None)`
decorator that caches the return value of an async function.

#### Scenario: First call computes and caches

- **WHEN** a `@cached(ttl=60)` decorated function is called for the first time
- **THEN** the function executes and its return value is cached

#### Scenario: Second call returns cached value

- **WHEN** a `@cached(ttl=60)` decorated function is called with the same arguments
  within the TTL
- **THEN** the cached value is returned without executing the function

#### Scenario: Expired cache recomputes

- **WHEN** the TTL has expired and the decorated function is called
- **THEN** the function executes again and the new result is cached

### Requirement: @cached derives cache key from function args

The system SHALL derive a cache key from the function name and arguments
when no explicit `key` is provided.

#### Scenario: Default key derivation

- **WHEN** `get_user("abc")` is called on a `@cached(ttl=60, namespace="users")` function
- **THEN** the cache key includes the namespace "users" and the argument "abc"

### Requirement: @cached supports custom key format

The system SHALL support a `key` parameter with Python format string syntax
using function parameter names.

#### Scenario: Custom key format

- **WHEN** `@cached(ttl=60, namespace="users", key="user:{user_id}")` is used
  and the function is called with `user_id="abc"`
- **THEN** the cache key is `"users:user:abc"`

### Requirement: @invalidates_on evicts cache after successful execution

The system SHALL provide `@invalidates_on(namespace, key)` that deletes
matching cache entries after the decorated function completes successfully.

#### Scenario: Invalidation after update

- **WHEN** an `@invalidates_on(namespace="users", key="user:{user_id}")` function
  completes successfully
- **THEN** the cache entry for that user is deleted

#### Scenario: No invalidation on exception

- **WHEN** an `@invalidates_on` decorated function raises an exception
- **THEN** no cache entries are deleted

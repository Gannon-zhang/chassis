# ADR-006: SQLite for Development, PostgreSQL for Production

## Status

Accepted

## Context

The database service needs a storage backend. During development, we need
fast iteration and zero configuration. In production, we need reliability,
concurrency, and scalability.

## Decision

We will use SQLite as the storage backend during development and provide
a clear path to PostgreSQL for production via a storage abstraction layer.

## Rationale

1. **Zero configuration**: SQLite requires no installation, no server process,
   no credentials. Works out of the box.
2. **Fast iteration**: SQLite databases are files. Reset test state by
   deleting a file. No Docker container needed.
3. **Abstraction layer**: The `StorageBackend` abstract base class allows
   swapping SQLite for PostgreSQL with no code changes above the storage layer.
4. **PostgreSQL compatibility**: SQLite's SQL dialect is close enough to
   PostgreSQL that queries translate easily.

## Consequences

### Positive

- New developers can run the full stack with zero setup.
- Tests run fast (in-memory SQLite for unit tests).
- The storage abstraction enforces clean layering.

### Negative

- SQLite has limited concurrency (single writer). Production-like load
  testing requires PostgreSQL.
- Some PostgreSQL features (array types, JSONB operators) are not available
  in SQLite.
- The abstraction layer adds one level of indirection.

## Implementation

The `StorageBackend` abstract base class defines the interface. Two
implementations exist:

- `MemoryBackend`: In-memory dict-based storage for unit tests (fastest)
- `SqliteBackend`: SQLite-based storage for development and integration tests
- `PostgresBackend`: PostgreSQL-based storage for production (future)

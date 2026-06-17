# ADR-009: Real Infrastructure Testing (No Mocks)

## Status

Accepted

## Context

Traditional unit testing practices advocate mocking external dependencies
(databases, caches, message queues). However, mocks introduce a critical risk:
they simulate behavior that may differ from reality. In an AI-generated
codebase, mocks make it easy for AI to write tests that pass against mocks
but fail against real infrastructure.

## Decision

We will use **real infrastructure** in all tests. Mocks are forbidden for
databases, caches, and message queues.

### Rules

1. **Real database**: Tests use a real SQLite database (or PostgreSQL in CI).
   No in-memory dicts pretending to be a database.
2. **Real Redis**: Tests use a real Redis instance.
3. **Clean state per test**: After each test, truncate all tables and flush
   Redis (`FLUSHDB`). No data leaks between tests.
4. **Deterministic setup**: Each test sets up its own required data. Tests
   never depend on data from other tests.
5. **Test-scoped database**: Each test uses a dedicated database file or
   database name, destroyed after the test run.

### What We DO Mock

- External HTTP APIs (third-party services we don't control)
- SMTP servers (email sending)
- File system operations that are not our storage layer (e.g., `/dev/random`)

### What We NEVER Mock

- Database connections, queries, or transactions
- Redis commands
- Message queue operations
- Internal services (test them through the real HTTP interface)

## Rationale

1. **Behavioral fidelity**: Real infrastructure reveals real bugs — SQL
   syntax errors, constraint violations, transaction isolation issues,
   Redis serialization problems. Mocks hide these.
2. **AI safety**: AI tends to write code that "looks right" against mocks
   but fails against real databases. Real infrastructure constrains AI
   to correct behavior.
3. **Refactoring confidence**: When we swap SQLite for PostgreSQL (ADR-006),
   the test suite will catch every incompatibility. Mocks would silently pass.
4. **Simpler test setup**: Fixtures that spin up a real SQLite database and
   Redis are simpler than mock setups that must simulate every edge case.

## Implementation

### Database Fixture

```python
@pytest.fixture
async def db() -> AsyncGenerator[AsyncConnection, None]:
    """Create a test database, run migrations, yield connection, then drop."""
    engine = create_async_engine("sqlite+aiosqlite:///test.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    # Cleanup: drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    os.remove("test.db")
```

### Per-Test Cleanup

```python
@pytest.fixture(autouse=True)
async def cleanup(db: AsyncConnection) -> AsyncGenerator[None, None]:
    """Truncate all tables before each test."""
    tables = ["documents", "collections"]
    for table in tables:
        await db.execute(text(f"DELETE FROM {table}"))
    await db.commit()
    yield
```

### Redis Fixture

```python
@pytest.fixture
async def redis() -> AsyncGenerator[Redis, None]:
    """Yield a Redis connection, then flush after the test."""
    r = Redis.from_url("redis://localhost:6379/1")
    yield r
    await r.flushdb()
    await r.close()
```

## Consequences

### Positive

- Tests catch real infrastructure issues.
- Safe to swap storage backends (SQLite → PostgreSQL).
- AI writes database-correct code from the start.
- No mock maintenance burden.

### Negative

- Tests are slower (real I/O vs in-memory).
- Requires Redis and database available in CI.
- Test data management requires more care.

## Context

`chassis-repo` is the second chassis package. It depends on `chassis-core` for
configuration and exception types, and on SQLAlchemy 2.0 for async ORM support.

Constraints:
- Real SQLite in tests (ADR-006). No mocking DB connections.
- Absolute strong typing (ADR-007). `BaseRepository[T]` uses `TypeVar` bound
  to `DeclarativeBase`.
- Business projects own their models. The repository operates on models the
  business defines.

## Goals / Non-Goals

**Goals:**
- `BaseRepository[T]`: generic CRUD with typed methods
- `SessionDep`: `Annotated[AsyncSession, Depends(get_session)]` for FastAPI DI
- `QueryFilter`, `Sort`, `Pagination`: immutable typed query building
- `setup_repo()`: wire session factory into FastAPI app state
- All tests use real SQLite with per-test table creation/destruction

**Non-Goals:**
- ORM model definitions (business owns that)
- Migrations (Alembic, business responsibility)
- Relationship traversal or joins (business writes custom queries)
- Redis caching of queries (that's `chassis-cache`)

## Decisions

### Decision 1: `BaseRepository[T]` is a concrete class, not a Protocol

Business projects subclass `BaseRepository[MyModel]` and inherit CRUD methods.
They add custom query methods directly. This is simpler than a Protocol —
business code calls `await repo.get_by_id(id)` directly.

**Rationale**: Protocols define interfaces to implement. But CRUD doesn't vary
between projects — it's the same pattern everywhere. Inheritance is the right
tool here. Custom queries are added as methods on the subclass.

**Alternative**: `CrudRepository` Protocol that business projects implement.
Rejected — forces every business project to implement the same CRUD methods.

### Decision 2: Session is injected per-request via Depends

`get_session` is an async generator. It creates a session from the factory
configured by `setup_repo()`, yields it, and commits/rolls back after the request.

```python
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with _session_factory() as session:
        yield session
```

Session lifecycle: create → yield → commit (if no exception) or rollback → close.

**Rationale**: FastAPI's dependency injection manages the session lifecycle
automatically. Business routes never call `session.commit()` or `session.close()`.

### Decision 3: SQLite for tests, PostgreSQL compatible queries

Tests use `sqlite+aiosqlite:///test.db` with `StaticPool` for single-connection
test isolation (SQLite doesn't handle concurrent writes). All SQL operations
use standard SQLAlchemy 2.0 syntax compatible with both SQLite and PostgreSQL.

### Decision 4: `Pagination` is 1-indexed, capped at 100

```python
class Pagination(BaseModel):
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=100)
```

**Rationale**: 1-indexed matches user expectations. Capped at 100 prevents
accidental large queries. This matches the CONTEXT.md API conventions.

## Risks / Trade-offs

- [Risk] Generic repository encourages thin wrappers that hide SQL
  → Mitigation: Repository exposes `self.session` so business can write
  raw SQLAlchemy queries for complex cases. The repository is a starting
  point, not a cage.
- [Risk] Auto-commit on success may hide partial failures
  → Mitigation: Document that business should use explicit transactions
  (`async with session.begin()`) for multi-step operations.
- [Risk] `StaticPool` with SQLite can cause hangs with concurrent tests
  → Mitigation: Use `pytest-xdist` with `--dist loadscope` or run SQLite
  tests sequentially.

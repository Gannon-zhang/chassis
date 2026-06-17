## Why

Every business project writes the same CRUD boilerplate: `create()`, `get_by_id()`,
`list()`, `update()`, `delete()`. Without a generic repository, each project
reinvents pagination, filtering, and session management. `chassis-repo` eliminates
this boilerplate with a typed, generic `BaseRepository[T]` that handles standard
CRUD while letting business code focus on custom queries.

## What Changes

- **New package**: `chassis-repo` — depends on `chassis-core` + `sqlalchemy`
- **New capability**: `BaseRepository[T]` — generic typed repository with
  `get_by_id()`, `list()`, `create()`, `update()`, `delete()` methods
- **New capability**: `SessionDep` — FastAPI dependency that injects an
  `AsyncSession` with per-request lifecycle
- **New capability**: Query model — `QueryFilter`, `Sort`, `Pagination` types
  for structured query building with field-level filtering, multi-field sorting,
  and offset/limit pagination
- **New capability**: `setup_repo()` — configures the database engine and session
  factory from `ChassisConfig.database_url`

## Capabilities

### New Capabilities

- `base-repository`: Generic `BaseRepository[T]` parameterized by SQLAlchemy model.
  Provides `get_by_id`, `list` (with filters/sort/pagination), `create`, `update`,
  `delete`. Business projects subclass to add custom queries.
- `session-di`: `SessionDep` type alias (`Annotated[AsyncSession, Depends(get_session)]`)
  and `get_session` async generator with per-request session lifecycle. Reads
  database URL from `ChassisConfig`. Supports both SQLite (dev) and PostgreSQL (prod).
- `query-model`: `QueryFilter` (field, operator, value), `Sort` (field, direction),
  `Pagination` (page, per_page) types. Operators: `eq`, `neq`, `gt`, `gte`, `lt`,
  `lte`, `in`, `like`.

### Modified Capabilities

None.

## Impact

- Creates `chassis/packages/repo/src/chassis_repo/` with `base.py`, `session.py`, `filters.py`
- Depends on: `chassis-core`, `sqlalchemy[asyncio]>=2.0`
- Uses real SQLite in tests (ADR-006). No mocking of database connections.
- Each test creates tables, runs, then drops tables — no data leaks between tests.

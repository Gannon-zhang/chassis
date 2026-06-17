## ADDED Requirements

### Requirement: get_session yields an AsyncSession per request

The system SHALL provide `get_session` — an async generator that creates an
`AsyncSession`, yields it, and closes it after the request completes.

#### Scenario: Session is yielded for a request

- **WHEN** a FastAPI route uses `session: SessionDep`
- **THEN** the route receives a working `AsyncSession` connected to the configured database

#### Scenario: Session is closed after request completes

- **WHEN** a request using `SessionDep` finishes successfully
- **THEN** the session is closed and returned to the connection pool

### Requirement: SessionDep provides typed session injection

The system SHALL provide `SessionDep` as `Annotated[AsyncSession, Depends(get_session)]`.

#### Scenario: SessionDep is compatible with FastAPI Depends

- **WHEN** a route uses `session: SessionDep`
- **THEN** FastAPI resolves the dependency and injects an `AsyncSession`

### Requirement: setup_repo configures database from ChassisConfig

The system SHALL provide `setup_repo(app: FastAPI, config: ChassisConfig | None = None)`
that creates a SQLAlchemy async engine and session factory from `ChassisConfig.database_url`.

#### Scenario: setup_repo with SQLite URL

- **WHEN** `setup_repo(app, ChassisConfig(database_url="sqlite+aiosqlite:///test.db"))` is called
- **THEN** the session factory is configured with a SQLite engine using `StaticPool`

#### Scenario: get_session uses the configured factory

- **WHEN** `setup_repo` has been called and a route uses `SessionDep`
- **THEN** the injected session comes from the factory configured by `setup_repo`

### Requirement: Session auto-commits on success, rolls back on exception

The system SHALL commit the session if the request completes without exception.
If an exception occurs, the session SHALL be rolled back.

#### Scenario: Successful request commits changes

- **WHEN** a route creates a User via the session and returns successfully
- **THEN** the User is persisted in the database

#### Scenario: Failed request rolls back changes

- **WHEN** a route creates a User via the session and then raises an exception
- **THEN** the User is NOT persisted in the database

## Why

Every chassis package (auth, cache, repo, admin) depends on shared configuration,
exception handling, security middleware, and dependency injection patterns. Without
`chassis-core`, each package would reinvent these foundations inconsistently.
This is the first capability — the chassis frame that everything else bolts onto.

## What Changes

- **New package**: `chassis-core` — the required foundation for all chassis packages
- **New capability**: `ChassisConfig` — typed, validated configuration from environment or code
- **New capability**: `ChassisException` hierarchy — typed errors with error codes, messages, and details
- **New capability**: `setup_security()` — registers CORS, CSP, HSTS, and rate limiting middleware on a FastAPI app
- **New capability**: Dependency injection helpers — `get_session`, `get_redis`, and type aliases (`SessionDep`, `RedisDep`)
- **New capability**: `AppBuilder` — optional builder API that calls `setup_*()` functions in correct order

## Capabilities

### New Capabilities

- `chassis-config`: Typed configuration model (`ChassisConfig`) read from environment variables or programmatic values. Validates at startup. All other chassis packages read their config from this.
- `chassis-exceptions`: Exception hierarchy rooted at `ChassisException`. Includes `NotFoundError`, `ValidationError`, `UnauthorizedError`, `ConflictError`. Each carries an error code, human-readable message, and optional details dict. Includes a FastAPI exception handler that renders them as the standard error response envelope.
- `chassis-security`: `setup_security(app, **options)` registers CORS (configurable origins), CSP headers, HSTS, CSRF protection, and rate limiting middleware. Business projects opt in to each by passing options.
- `chassis-di`: Dependency injection building blocks. `get_session` and `get_redis` async generators with session/connection lifecycle management. Type aliases `SessionDep` and `RedisDep` for FastAPI `Depends()` usage.

### Modified Capabilities

None — this is the first capability.

## Impact

- Creates `chassis/packages/core/src/chassis_core/` with `config.py`, `exceptions.py`, `app.py`, `di.py`
- Depends on: `fastapi`, `pydantic` (already in pyproject.toml)
- No chassis internal dependencies (core is the root of the dependency graph)
- All future chassis packages will depend on `chassis-core`

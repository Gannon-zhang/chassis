## Context

`chassis-core` is the foundation package. Every other chassis package depends on it.
It must be minimal, stable, and well-typed. The current state is an empty package
skeleton — `pyproject.toml` exists with fastapi and pydantic dependencies, but no
source code.

Constraints:
- Business projects own the FastAPI app (ADR-004). Core never calls `uvicorn.run()`.
- Absolute strong typing (ADR-007). pyright strict mode. No `Any`.
- Real infrastructure testing (ADR-006). No mocking DB/Redis in tests.
- SDD + DDD + TDD (ADR-002). Spec first, domain model second, tests third.

## Goals / Non-Goals

**Goals:**
- `ChassisConfig`: a single Pydantic `BaseSettings` model that all other packages extend
- `ChassisException`: typed exception hierarchy with FastAPI exception handlers
- `setup_security()`: configure CORS, CSP, HSTS, rate limiting on a FastAPI app
- `get_session` / `get_redis`: async generator dependencies for DI
- All public APIs have complete type annotations

**Non-Goals:**
- Actual authentication logic (that's chassis-auth)
- Database ORM or migrations (that's chassis-repo)
- Admin panel (that's chassis-admin)
- File storage (that's chassis-storage)

## Decisions

### Decision 1: Pydantic `BaseSettings` for config

Use Pydantic's `BaseSettings` with `SettingsConfigDict(env_prefix="CHASSIS_")`.
Business projects subclass `ChassisConfig` and add their own fields.

**Rationale**: Pydantic `BaseSettings` auto-reads from environment variables,
`.env` files, and programmatic defaults. It validates types at construction time.
This is the standard FastAPI ecosystem pattern.

**Alternative**: Custom config loader with `os.environ`. Rejected — less type-safe,
no validation.

### Decision 2: Exception hierarchy with error codes

```
ChassisException (base)
├── NotFoundError (404)
├── ValidationError (422)
├── UnauthorizedError (401)
├── ForbiddenError (403)
├── ConflictError (409)
└── InternalError (500)
```

Each carries `code: str`, `message: str`, `details: dict[str, object] | None`.
A FastAPI exception handler registered by `setup_core()` catches `ChassisException`
and renders the standard error response envelope from CONTEXT.md.

**Rationale**: Typed exceptions mean FastAPI can render consistent error responses
without business projects writing error handlers. Error codes are machine-readable
strings (e.g., `"NOT_FOUND"`, `"VALIDATION_ERROR"`).

### Decision 3: `setup_security()` opts in to each middleware

```python
def setup_security(
    app: FastAPI,
    *,
    cors: CorsConfig | None = None,
    csp: CspConfig | None = None,
    hsts: HstsConfig | None = None,
    rate_limit: RateLimitConfig | None = None,
) -> None:
```

Each config being `None` means "don't register this middleware." This allows
business projects to pick exactly what they need.

**Rationale**: Not all projects need rate limiting. A headless API might only
want CORS + HSTS. Making each opt-in avoids unnecessary middleware overhead.

### Decision 4: DI generators with type aliases

```python
SessionDep = Annotated[AsyncSession, Depends(get_session)]
RedisDep = Annotated[Redis, Depends(get_redis)]
```

Type aliases make route signatures concise. The `Annotated` pattern is
the recommended FastAPI approach (over `Depends(get_session)` inline).

**Alternative**: Inline `Depends()` in every route signature. Rejected —
verbose and error-prone (typo in `get_session` produces runtime error).

## Risks / Trade-offs

- [Risk] `ChassisConfig` too rigid for some business projects
  → Mitigation: All fields have sensible defaults. Business can subclass
  and override. `extra = "allow"` on the Pydantic model.
- [Risk] Security middleware ordering matters (CORS before auth)
  → Mitigation: `setup_security()` registers in correct order internally.
  Document the order in docstrings.
- [Risk] `get_session` depends on SQLAlchemy, but core shouldn't depend on it
  → Mitigation: `get_session` lives in `chassis-repo`, not `chassis-core`.
  Core only provides the DI pattern and `RedisDep`.

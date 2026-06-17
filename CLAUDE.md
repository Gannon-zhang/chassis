# my-baas: Backend as a Service Platform

## Project Identity

my-baas is a microservices-based Backend-as-a-Service platform. It provides
database, authentication, file storage, and other backend capabilities as
independent services. Each capability is independently deployable, scalable,
and testable.

**Core Principle: Zero hand-written code.** All implementation code is written
by AI (Claude Code) under human supervision. Human effort goes into defining
requirements, reviewing plans, and verifying correctness.

## Hard Rules (Must Never Be Violated)

### Rule 1: Test-Driven Development is THE LAW

- Write the test BEFORE you write the implementation.
- RED phase: the test must fail with a clear error.
- GREEN phase: write the minimum code to pass.
- REFACTOR phase: improve while tests stay green.
- NEVER commit code without a corresponding test.
- NEVER mark a test as skipped or commented out without approval.

### Rule 2: Plan Before Code

- Every feature, no matter how small, requires a written plan.
- A plan includes: files to change, test strategy, data model, API contract.
- Present the plan to the user. Wait for explicit approval.
- NEVER write implementation code before the plan is approved.
- Small refactors (rename, extract method) do not require a plan, but
  the rename must still be validated by existing tests.

### Rule 3: No Unreviewed Changes

- ALL changes must be presented for review after implementation.
- The user must explicitly approve before a commit is made (unless the
  user has pre-approved the entire feature).
- CLAUDE.md and CONTEXT.md changes require EXPLICIT approval.

### Rule 4: Service Boundaries Are Sacred

- Services NEVER import from each other's source code.
- Services NEVER share a database or cache.
- Services communicate ONLY via REST/HTTP through the gateway.
- The shared library is the ONLY code sharing mechanism.
- A service may be replaced without affecting other services.

## Code Conventions

### Python

- Python 3.12+ (match statements, type parameter syntax, etc.)
- Type hints on ALL function signatures and public methods.
- Async functions for ALL I/O-bound operations.
- No `Any` where a concrete type exists. Prefer `TypeVar`, `Protocol`, or
  `Generic` over `Any`.
- Prefer `|` union syntax over `Optional[]`.
- Use `Self` return type for class methods returning `self`.

### Naming

- **Modules**: `snake_case`
- **Classes**: `PascalCase`
- **Functions/Methods**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private members**: `_leading_underscore`
- **Pydantic models**: `PascalCase`, suffix with `Model` or `Request`/`Response`
- **FastAPI route files**: plural nouns (`collections.py`, `documents.py`)
- **Test files**: `test_<module>.py`
- **Test functions**: `test_<behavior>_<condition>` or `test_<given>_<when>_<then>`

### Formatting and Linting

- **Formatter**: `ruff format` (line length 100)
- **Linter**: `ruff check` with all default rules
- **Import sorting**: `ruff check --select I`
- **Type checker**: `pyright` (strict mode for services, standard for tests)
- All linting and type checking must pass before commit.

### Architecture

- **API Gateway** (`services/gateway`): The only public entry point.
  - Handles authentication, rate limiting, request routing.
  - Proxies requests to internal services.
  - Never contains business logic.
- **Internal Services** (`services/*`): Own their domain completely.
  - Own their data, schema, and API contract.
  - Listen on internal ports (not exposed to host).
  - Return structured JSON responses.
- **Shared Library** (`shared/src/my_baas_shared`): Common code only.
  - Models, middleware, configuration, utilities.
  - NO business logic belongs here.
  - Minimal dependencies to keep the surface small.

### Testing

- **Framework**: pytest + pytest-asyncio
- **Test location**: `<service>/tests/`, mirroring the source tree.
- **Fixtures**: Use `conftest.py` for shared fixtures. Prefer `factory` pattern
  over `conftest` for test data creation.
- **Mocking**: Mock at the I/O boundary (storage interface, HTTP client).
  Never mock internal functions.
- **Determinism**: No tests depend on network availability. External services
  are always mocked.
- **Coverage target**: Minimum 90% line coverage for services.
- **Naming**: `test_<module>_<scenario>.py` or `test_<behavior>.py`.
- **Test data**: Use factories or builders, never real data.

### Dependencies

- Each service has its own `pyproject.toml` with its specific dependencies.
- The shared library has its own `pyproject.toml`.
- Dependencies must be pinned to minor versions (e.g., `fastapi>=0.115.0,<0.116`).
- Minimize dependencies. Before adding one, ask: can we do this with stdlib?

## Workflow

### Proposing a Change

1. Read the relevant context (CONTEXT.md, ADRs, existing code).
2. Design the plan with test strategy, data model, and API contract.
3. Present the plan to the user: "I propose..."
4. Wait for approval (or feedback).

### Implementing a Change

1. Create test files (RED: watch them fail).
2. Implement the minimum production code (GREEN: watch them pass).
3. Refactor while keeping tests green.
4. Run the full test suite.
5. Run linting and type checks.
6. Present results for review.

### Committing

1. All tests pass.
2. Linting passes.
3. Type checking passes.
4. User has reviewed and approved.
5. Use conventional commits format: `type(scope): description`
   Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`

## Anti-Patterns (Forbidden Actions)

- NO implementation before tests.
- NO cross-service imports.
- NO shared databases between services.
- NO committing failing tests.
- NO skipping type hints.
- NO `Any` where concrete types exist.
- NO wildcard imports (`from x import *`).
- NO bare `except:` clauses.
- NO `print()` for logging (use `structlog` or `logging`).
- NO mutable default arguments.
- NO commented-out code.
- NO TODO/FIXME without an associated plan.
- NO modification of CLAUDE.md or CONTEXT.md without explicit user approval.
- NO adding dependencies without justification in the plan.
- NO committing to main branch directly (branch + PR flow).

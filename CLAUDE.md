# Chassis: Modular Backend Chassis for Python

## Project Identity

Chassis is a **modular backend chassis** — a collection of Python packages that
provide all non-business capabilities for FastAPI projects. Business projects
install only what they need:

```toml
# Project A: needs WeChat login + Redis cache
dependencies = ["chassis-core", "chassis-auth[wechat]", "chassis-cache[redis]"]

# Project B: needs Google login + file storage + admin panel
dependencies = ["chassis-core", "chassis-auth[google]", "chassis-storage[s3]", "chassis-admin"]
```

The chassis provides the frame, suspension, and brakes. The business project
provides the engine and body. Chassis never owns the application process —
the business project does.

**Core Principle: Zero hand-written code.** All implementation code is written
by AI (Claude Code) under human supervision. Human effort goes into defining
requirements, reviewing plans, and verifying correctness.

## Development Methodology: SDD + DDD + TDD

### Layer 1: SDD (Spec-Driven Development)

- Every capability begins with an OpenSpec spec (`/opsx:propose`).
- Specs are managed by `@fission-ai/openspec` CLI in `openspec/`.
- A spec includes: user stories, API contracts, data models, error scenarios,
  acceptance criteria.
- No code is written until the spec is reviewed and approved.
- `openspec validate --strict` must pass before implementation.

### Layer 2: DDD (Domain-Driven Design)

- Code is organized around the domain model defined in CONTEXT.md.
- Ubiquitous language: use the exact terms from CONTEXT.md in code.
- Each chassis module owns a bounded context.
- Domain logic lives in `domain/` packages within each module, separate
  from infrastructure.
- Business projects extend domain entities; the chassis provides base classes.

### Layer 3: TDD (Test-Driven Development)

- RED: write a failing test that expresses the spec's acceptance criteria.
- GREEN: write the minimum code to pass.
- REFACTOR: improve design while tests stay green.
- NEVER commit code without a corresponding test.
- Tests use real infrastructure (see ADR-006).

## Hard Rules (Must Never Be Violated)

### Rule 1: Spec First, Then Test, Then Code

- Write the OpenSpec spec → get approval.
- Write the test (RED) → verify it fails.
- Write the implementation (GREEN) → verify it passes.
- Refactor → verify tests still pass.
- This order is absolute.

### Rule 2: Plan Before Code

- Every feature requires a written plan referencing the spec.
- Present the plan to the user. Wait for explicit approval.
- NEVER write implementation code before the plan is approved.

### Rule 3: Absolute Strong Typing

- **Every variable, parameter, return type, and attribute MUST have an
  explicit type annotation.**
- `pyright` runs in **strict** mode. All strict diagnostics are errors.
- `Any` is FORBIDDEN unless genuinely dynamic at runtime.
- `dict` without type args is forbidden — write `dict[str, int]`.
- `list` without type args is forbidden — write `list[str]`.
- `Optional[x]` is forbidden — use `x | None`.
- No `# type: ignore` without a comment explaining why and approval.

### Rule 4: Library Mode — Business Owns the App

- Chassis provides `setup_*()` functions, not a framework that owns the process.
- The business project creates its own FastAPI app and calls `setup_*()`.
- Chassis never calls `uvicorn.run()` or owns the server lifecycle.
- Business can customize any chassis behavior via Protocol classes.

### Rule 5: Module Boundaries Are Enforced by Dependency

- Each `chassis-*` package declares its own dependencies explicitly.
- `chassis-core` has zero chassis dependencies (only FastAPI + Pydantic).
- `chassis-repo` depends on `chassis-core`.
- `chassis-admin` depends on `chassis-core` + `chassis-repo`.
- Circular dependencies between chassis packages are FORBIDDEN.
- The dependency graph must remain a DAG.

## Code Conventions

### Python

- Python 3.12+ (match statements, type parameter syntax).
- Type hints on **every** variable, parameter, return type, and attribute.
- Async functions for ALL I/O-bound operations.
- Prefer `|` union syntax over `Union[]`.
- Use `Self` return type for class methods returning `self`.
- Use `Final` for constants that should not be reassigned.
- Use `Protocol` for interfaces that business projects implement.

### Protocol Pattern

Chassis defines capabilities as Protocols. Business projects implement them:

```python
# chassis-auth defines:
class AuthProvider(Protocol):
    async def authenticate(self, credential: Credential) -> User | None: ...
    async def refresh(self, token: RefreshToken) -> TokenPair | None: ...

# Business project implements:
class WeChatProvider(AuthProvider):
    async def authenticate(self, credential: Credential) -> User | None:
        # WeChat-specific OAuth flow
        ...
```

### Naming

- **Modules**: `snake_case`
- **Classes**: `PascalCase`
- **Functions/Methods**: `snake_case`
- **Protocols**: `PascalCase`, descriptive (`AuthProvider`, `CacheBackend`)
- **Pydantic models**: `PascalCase`, suffix with `Model` or `Request`/`Response`
- **Test files**: `test_<module>.py`
- **Test functions**: `test_<behavior>_<condition>`

### Formatting and Linting

- **Formatter**: `ruff format` (line length 100)
- **Linter**: `ruff check`
- **Type checker**: `pyright` **strict mode**
- **Package manager**: `uv` (not pip)
- All checks must pass before commit.

### Architecture

```
Business Project
├── src/business/
│   ├── models.py        # SQLAlchemy models
│   ├── routes.py        # FastAPI routes (business logic)
│   └── providers.py     # Implements chassis Protocols
│
│   pip install chassis-core chassis-repo chassis-cache
│
└── main.py:
    from fastapi import FastAPI
    from chassis_core import setup_security, setup_auth
    from chassis_repo import setup_repo

    app = FastAPI()
    setup_security(app)
    setup_repo(app, database_url="postgresql://...")
    setup_auth(app, providers=[MyWeChatProvider()])
```

### Testing

- **Framework**: pytest + pytest-asyncio
- **Infrastructure**: Tests MUST use real infrastructure (SQLite, Redis).
  NEVER mock databases, caches, or message queues. See ADR-006.
- **Per-test cleanup**: After each test, truncate tables and flush Redis.
- **What we DO mock**: External HTTP APIs (third-party services), SMTP.
- **What we NEVER mock**: Databases, Redis, message queues.
- **Coverage target**: Minimum 90% line coverage.

### Dependencies

- Each chassis package has its own `pyproject.toml`.
- Dependencies pinned to minor versions (`fastapi>=0.115.0,<0.116`).
- Minimize dependencies. Before adding one, ask: can we do this with stdlib?

## Spec System (OpenSpec)

Managed by `@fission-ai/openspec` CLI in `openspec/`.

### Workflow

```
/opsx:propose "Add Redis cache invalidation"  # Create proposal + spec
openspec validate --strict                     # Validate formatting
/opsx:apply                                    # Implement (TDD)
openspec archive <change-name>                 # Merge into specs/
```

## Workflow

### Proposing a Change

1. Read the relevant context (specs, CONTEXT.md, ADRs).
2. Design the plan with test strategy, domain model, and API contract.
3. Present the plan to the user.
4. Wait for approval.

### Implementing a Change

1. Ensure the spec is approved.
2. Create test files (RED).
3. Implement the minimum production code (GREEN).
4. Refactor while keeping tests green.
5. Run full test suite + lint + strict type check.
6. Present results for review.

### Committing

1. All tests pass. Linting passes. Strict type checking passes.
2. User has reviewed and approved.
3. Conventional commits in English: `type(scope): description`
   Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `spec`

## Anti-Patterns (Forbidden Actions)

- NO implementation before spec approval.
- NO implementation before tests.
- NO missing type annotations — every line is typed.
- NO `Any` without justification.
- NO untyped `dict`, `list`, `set` — always provide type args.
- NO `Optional[x]` — use `x | None`.
- NO wildcard imports.
- NO bare `except:`.
- NO `print()` for logging.
- NO mutable default arguments.
- NO commented-out code.
- NO TODO/FIXME without an associated plan.
- NO chassis package depending on a business project.
- NO circular dependencies between chassis packages.
- NO modification of CLAUDE.md or CONTEXT.md without explicit approval.
- NO adding dependencies without justification.

# my-baas: Backend as a Service Platform

## Project Identity

my-baas is a microservices-based Backend-as-a-Service platform. It provides
database, authentication, file storage, and other backend capabilities as
independent services. Each capability is independently deployable, scalable,
and testable.

**Core Principle: Zero hand-written code.** All implementation code is written
by AI (Claude Code) under human supervision. Human effort goes into defining
requirements, reviewing plans, and verifying correctness.

## Development Methodology: SDD + DDD + TDD

This project follows a three-layered development methodology:

### Layer 1: SDD (Spec-Driven Development)

- Every capability begins with a **spec** written in OpenSpec format.
- Specs live in `docs/specs/` and define the WHAT before any HOW.
- A spec includes: user stories, API contracts, data models, error scenarios,
  acceptance criteria.
- No code is written until the spec is reviewed and approved.
- Specs are the source of truth. If code disagrees with spec, the spec wins.

### Layer 2: DDD (Domain-Driven Design)

- Code is organized around the domain model defined in CONTEXT.md.
- Ubiquitous language: use the exact terms from CONTEXT.md in code
  (Tenant, Application, Collection, Document — never synonyms).
- Each microservice owns a bounded context.
- Domain logic lives in a `domain/` package within each service, separate
  from infrastructure (routes, storage, config).
- Aggregate roots, entities, and value objects are explicit in the code
  structure.

### Layer 3: TDD (Test-Driven Development)

- RED: write a failing test that expresses the spec's acceptance criteria.
- GREEN: write the minimum code to pass.
- REFACTOR: improve design while tests stay green.
- NEVER commit code without a corresponding test.
- NEVER mark a test as skipped or commented out without approval.

## Hard Rules (Must Never Be Violated)

### Rule 1: Spec First, Then Test, Then Code

- Write the OpenSpec spec → get approval.
- Write the test (RED) → verify it fails.
- Write the implementation (GREEN) → verify it passes.
- Refactor → verify tests still pass.
- This order is absolute. Never skip ahead.

### Rule 2: Plan Before Code

- Every feature, no matter how small, requires a written plan.
- A plan references the spec, and includes: files to change, test strategy,
  data model, API contract.
- Present the plan to the user. Wait for explicit approval.
- NEVER write implementation code before the plan is approved.

### Rule 3: Absolute Strong Typing

- **Every variable, parameter, return type, and attribute MUST have an
  explicit type annotation.** No exceptions.
- `pyright` runs in **strict** mode. All strict diagnostics are errors.
- `Any` is FORBIDDEN unless the value is genuinely, provably dynamic at
  runtime (e.g., deserialized user JSON whose shape is unknown).
  Even then, prefer `JsonValue = dict[str, JsonValue] | list[JsonValue] | str | int | float | bool | None`.
- Use `TypeVar`, `Protocol`, `Generic`, `Union`, `Literal`, `TypedDict`,
  `NamedTuple` — whatever expresses the type precisely.
- No `# type: ignore` without a comment explaining why and approval.
- `dict` without type args is forbidden — write `dict[str, int]`.
- `list` without type args is forbidden — write `list[str]`.
- `Optional[x]` is forbidden — use `x | None`.
- All dataclasses, Pydantic models, and functions must have `-> ReturnType`.
- `__init__` return annotation is the only permitted omission.

### Rule 4: Service Boundaries Are Sacred

- Services NEVER import from each other's source code.
- Services NEVER share a database or cache.
- Services communicate ONLY via REST/HTTP through the gateway.
- The shared library is the ONLY code sharing mechanism.
- A service may be replaced without affecting other services.

## Code Conventions

### Python

- Python 3.12+ (match statements, type parameter syntax, etc.)
- Type hints on **every** variable, parameter, return type, and attribute.
  No inferred types — be explicit.
- Async functions for ALL I/O-bound operations.
- Prefer `|` union syntax over `Union[]`.
- Use `Self` return type for class methods returning `self`.
- Use `Final` for constants that should not be reassigned.
- Use `TypeGuard` for user-defined type narrowing.

### Domain-Driven Design Conventions

- Each service has a `domain/` package containing:
  - `entities.py` — aggregate roots with identity
  - `value_objects.py` — immutable values without identity
  - `repositories.py` — abstract interfaces for persistence
  - `services.py` — domain services for cross-entity logic
- Infrastructure layer (`routes/`, `storage/`, `config/`) depends on domain,
  never the reverse.
- Use the ubiquitous language from CONTEXT.md in all identifiers.
  If CONTEXT.md says "Collection", the class is `Collection`, not `Table`
  or `Schema`.

### Naming

- **Modules**: `snake_case`
- **Classes**: `PascalCase`
- **Functions/Methods**: `snake_case`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private members**: `_leading_underscore`
- **Pydantic models**: `PascalCase`, suffix with `Model` or `Request`/`Response`
- **Domain entities**: `PascalCase`, no suffix (e.g., `Collection`, `Document`)
- **Value objects**: `PascalCase`, no suffix (e.g., `TenantId`, `CollectionName`)
- **FastAPI route files**: plural nouns (`collections.py`, `documents.py`)
- **Test files**: `test_<module>.py`
- **Test functions**: `test_<behavior>_<condition>` or `test_<given>_<when>_<then>`

### Formatting and Linting

- **Formatter**: `ruff format` (line length 100)
- **Linter**: `ruff check` with all default rules
- **Import sorting**: `ruff check --select I`
- **Type checker**: `pyright` **strict mode** — all strict diagnostics are errors.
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
- **Infrastructure**: Tests MUST use real infrastructure — real SQLite database,
  real Redis instance. NEVER mock databases, caches, or message queues.
  See ADR-009.
- **Per-test cleanup**: After each test, truncate all tables and flush Redis
  (`FLUSHDB`). Each test sets up its own data. No data leaks between tests.
  Use `autouse=True` fixtures for automatic cleanup.
- **What we DO mock**: External HTTP APIs (third-party services), SMTP servers.
- **What we NEVER mock**: Databases, Redis, message queues, internal services.
- **Fixtures**: Use `conftest.py` for shared infrastructure fixtures (db engine,
  Redis client). Use `factory` pattern for test data creation.
- **Coverage target**: Minimum 90% line coverage for services.
- **Naming**: `test_<module>_<scenario>.py` or `test_<behavior>.py`.
- **Test data**: Use factories or builders. Test data should be minimal and
  clearly related to the scenario being tested.

### Dependencies

- Each service has its own `pyproject.toml` with its specific dependencies.
- The shared library has its own `pyproject.toml`.
- Dependencies must be pinned to minor versions (e.g., `fastapi>=0.115.0,<0.116`).
- Minimize dependencies. Before adding one, ask: can we do this with stdlib?

## Spec System (OpenSpec)

Specs are the project's single source of truth. They are managed by the
OpenSpec CLI (`@fission-ai/openspec`) and live in the `openspec/` directory.

### OpenSpec CLI

- `openspec validate --all` — validate all specs and changes
- `openspec validate --strict` — treat warnings as errors
- `openspec list` — list active changes
- `openspec show <name>` — display a specific change
- `openspec archive <name>` — archive completed spec, merge into `specs/`

### Claude Code Integration

- `/opsx:propose "<idea>"` — create a new proposal (proposal, specs, design, tasks)
- `/opsx:apply` — apply a change (TDD implementation)
- `/opsx:archive` — archive a completed change

### Spec Lifecycle

1. **Proposed**: `/opsx:propose` creates proposal + spec delta + design + tasks.
2. **Validated**: `openspec validate` passes with no errors.
3. **Approved**: User reviews and approves the proposal.
4. **Implemented**: All acceptance criteria have passing tests.
5. **Archived**: `openspec archive` merges spec deltas into `specs/`, cleans up change directory.

### Directory Structure (managed by OpenSpec CLI)

```
openspec/
├── specs/              # Current system behavior (the "what is")
│   ├── database/
│   └── gateway/
└── changes/            # Active proposals (the "what will change")
    └── add-document-query/
        ├── proposal.md
        ├── specs.md
        ├── design.md
        └── tasks.md
```

## Workflow

### Proposing a Change

1. Read the relevant context (specs, CONTEXT.md, ADRs, existing code).
2. Design the plan with test strategy, domain model, and API contract.
3. Present the plan to the user: "I propose..."
4. Wait for approval (or feedback).

### Implementing a Change

1. Ensure the spec is approved.
2. Create test files (RED: watch them fail).
3. Implement the minimum production code (GREEN: watch them pass).
4. Refactor while keeping tests green.
5. Run the full test suite.
6. Run linting, strict type checking, and format check.
7. Present results for review.

### Committing

1. All tests pass.
2. Linting passes.
3. Strict type checking passes (pyright with strict mode).
4. User has reviewed and approved.
5. Use conventional commits format in English:
   `type(scope): description`
   Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `spec`

## Anti-Patterns (Forbidden Actions)

- NO implementation before spec approval.
- NO implementation before tests.
- NO cross-service imports.
- NO shared databases between services.
- NO committing failing tests.
- NO missing or omitted type annotations — every line is typed.
- NO `Any` without a comment justifying why it's unavoidable.
- NO `# type: ignore` without explanation and approval.
- NO untyped `dict`, `list`, `set`, `tuple` — always provide type args.
- NO `Optional[x]` — use `x | None`.
- NO wildcard imports (`from x import *`).
- NO bare `except:` clauses.
- NO `print()` for logging (use `structlog` or `logging`).
- NO mutable default arguments.
- NO commented-out code.
- NO TODO/FIXME without an associated plan or issue.
- NO modification of CLAUDE.md or CONTEXT.md without explicit user approval.
- NO adding dependencies without justification in the plan.
- NO committing to main branch directly (branch + PR flow).

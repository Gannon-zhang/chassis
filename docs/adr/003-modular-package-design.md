# ADR-003: Modular Package Design

## Status

Accepted

## Context

Chassis provides multiple capabilities (auth, cache, repo, admin, security,
storage). We must decide how to organize these into packages. Options include:
a single monolithic package, or multiple independently installable packages.

## Decision

Each capability is a **separate PyPI package** (`chassis-core`,
`chassis-auth`, etc.) with explicit dependencies. They live in a single
monorepo under `chassis/packages/`.

### Package Rules

1. **`chassis-core` is the only required package.** It has zero chassis
   dependencies (only FastAPI + Pydantic).
2. **Each package declares its own dependencies.** `chassis-repo` lists
   `chassis-core` and `sqlalchemy` as dependencies.
3. **Dependency graph must be a DAG.** No circular dependencies between
   chassis packages.
4. **Each package has its own version.** `chassis-auth` can reach 2.0
   while `chassis-storage` is still at 0.3.
5. **Extras for provider-specific dependencies:**
   `chassis-auth[wechat]` pulls in WeChat SDK, `chassis-cache[redis]`
   pulls in `redis-py`.

## Rationale

1. **Minimal install footprint**: A headless API that only needs auth and
   repo shouldn't install Jinja2 (admin dependency) or boto3 (S3 dependency).
2. **Independent evolution**: `chassis-cache` can adopt a new Redis client
   without forcing all projects to upgrade.
3. **Clear dependency reasoning**: Each package's `pyproject.toml` is a
   manifest of exactly what it needs.
4. **Ecosystem convention**: This mirrors NestJS (`@nestjs/core`,
   `@nestjs/jwt`), Symfony (`symfony/security`, `symfony/cache`), and
   Spring Boot starters.

## Consequences

### Positive

- Business projects have minimal dependency footprints.
- Each package can be versioned and released independently.
- New capabilities can be added without touching existing packages.

### Negative

- More `pyproject.toml` files to maintain.
- Cross-package integration testing requires installing multiple packages.
- Version compatibility must be documented (e.g., `chassis-admin>=2.0`
  requires `chassis-repo>=2.0`).

## Directory Structure

```
chassis/
├── pyproject.toml            # Workspace config (uv)
└── packages/
    ├── core/
    │   ├── pyproject.toml    # chassis-core
    │   └── src/chassis_core/
    ├── repo/
    │   ├── pyproject.toml    # chassis-repo
    │   └── src/chassis_repo/
    ├── auth/
    │   ├── pyproject.toml    # chassis-auth
    │   └── src/chassis_auth/
    └── ...
```

# ADR-003: Monorepo Structure with Shared Library

## Status

Accepted

## Context

Microservices need shared code (base models, common middleware, utilities).
Using separate repositories per service would make sharing code cumbersome
and would slow development.

## Decision

We will use a monorepo with the following structure:

- `services/` — each service in its own subdirectory with its own `pyproject.toml`
- `shared/src/my_baas_shared/` — an installable shared library package
- Services install the shared library as an editable dependency

## Rationale

1. **Single source of truth**: All code in one repository with one version.
2. **Atomic changes**: A change that touches shared code and a service can
   be in a single commit.
3. **Simplified CI**: One CI pipeline covers everything.
4. **Code sharing**: The shared library provides a controlled mechanism for
   sharing code without cross-service imports.

## Consequences

### Positive

- Easy to find and modify shared code.
- Atomic commits across services.
- Simplified developer setup (one repo to clone).

### Negative

- Monorepo can grow large over time.
- CI can become a bottleneck if not optimized.
- Requires discipline to maintain service boundaries (no accidental coupling).

## Tooling

- `pip install -e shared/src` installs the shared library in dev mode.
- `ruff` is configured at the root level to cover all services.
- Each service has its own test command for focused testing.
- `make test` runs ALL tests across the monorepo.

# ADR-001: Chassis Architecture — Library, Not Service

## Status

Accepted

## Context

The project was initially conceived as a BaaS (Backend as a Service) platform
with microservices, API Gateway, multi-tenant isolation, and public HTTP APIs.
After clarification, the actual need is fundamentally different: a modular
**backend chassis** that business projects import as a library to get
non-business capabilities (auth, caching, repository, admin, security,
storage). There is no platform, no tenants, no public API.

## Decision

Chassis is a **collection of independently installable Python packages**.
Each package provides one non-business capability. Business projects
install only what they need via `pip install chassis-*`.

### Key Design Principles

1. **Library mode**: Chassis provides `setup_*()` functions. The business
   project creates and owns the FastAPI app.
2. **Protocol-based extension**: Chassis defines `Protocol` classes for
   capabilities that need business-specific implementation (auth providers,
   storage backends). Business projects implement the protocols.
3. **Dependency DAG**: `chassis-core` is the only required package. All
   other packages depend on it. Circular dependencies are forbidden.
4. **No platform**: No tenant concept, no API Gateway, no internal HTTP
   between services. Chassis modules are Python imports.

### Package Graph

```
chassis-core
  ├── chassis-repo
  ├── chassis-auth
  ├── chassis-cache
  ├── chassis-security
  ├── chassis-storage
  └── chassis-admin (also depends on chassis-repo)
```

## Rationale

1. **Business owns the process**: The business project decides how to deploy,
   which server to use, and how to configure the application. Chassis never
   calls `uvicorn.run()`.
2. **Pay for what you use**: A project that only needs auth and repo doesn't
   install cache, admin, or storage packages.
3. **Protocols enable substitution**: Business projects can swap out any
   chassis behavior by implementing a Protocol, without forking chassis code.
4. **Pythonic**: This is how FastAPI middleware, Starlette plugins, and
   SQLAlchemy extensions work. Chassis follows ecosystem conventions.

## Consequences

### Positive

- Business projects remain standard FastAPI apps.
- Each chassis package can evolve independently.
- Protocol design enables clean testing and customization.
- No deployment infrastructure needed (no containers, no orchestration).

### Negative

- Must maintain API stability across packages (`chassis-core` changes
  affect all dependents).
- Version compatibility matrix grows with package count.
- Less "batteries-included" than Django — business picks and chooses,
  which requires more decisions.

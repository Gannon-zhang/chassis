# Chassis Domain Language

## Core Concepts

### Chassis

The modular backend chassis itself — a collection of independently installable
Python packages that provide non-business capabilities. Like a car chassis,
it provides the frame, suspension, steering, and brakes. The business project
provides the engine (business logic) and body (presentation).

- Installed via `pip install chassis-core chassis-auth chassis-repo ...`
- Never owns the application process
- Each module is independently versioned
- Business projects pick only what they need

### Business Project

A FastAPI application that uses chassis packages. It:

- Creates its own `FastAPI` app instance
- Calls `setup_*()` functions from chassis modules
- Implements chassis Protocols for custom behavior
- Owns its database schema and migrations
- Contains only business logic — non-business concerns are delegated to chassis

### Module

An independently installable chassis package (`chassis-core`, `chassis-auth`,
etc.). Each module:

- Has its own `pyproject.toml` with explicit dependencies
- Provides `setup_*()` functions that configure FastAPI middleware/routes
- Exposes Protocols for business projects to implement
- Owns a single bounded context
- Must not have circular dependencies with other chassis modules

### Protocol

A Python `Protocol` class defined by a chassis module that business projects
implement. Protocols define the contract between chassis and business code.

```python
class AuthProvider(Protocol):
    async def authenticate(self, credential: Credential) -> User | None: ...
```

The chassis provides a default implementation. The business project can
override it by providing a class that satisfies the same Protocol.

### Setup Function

A function that configures a chassis capability on a FastAPI app:

```python
from chassis_core import setup_security
from chassis_auth import setup_auth
from chassis_cache import setup_cache

app = FastAPI()
setup_security(app, cors_origins=["https://myapp.com"])
setup_auth(app, providers=[WeChatProvider()])
setup_cache(app, redis_url="redis://localhost:6379/0")
```

Setup functions register middleware, mount routers, configure dependency
injection, and validate configuration. They are idempotent — calling twice
with the same config is safe.

## Module Catalog

### chassis-core

The required foundation. Every chassis-based project depends on it.

- **Provides**: `ChassisConfig`, `ChassisException`, `setup_security()`,
  dependency injection base classes
- **Dependencies**: fastapi, pydantic
- **Protocols**: None (pure foundation)

### chassis-repo

Generic repository layer for SQLAlchemy models.

- **Provides**: `BaseRepository[T]`, `SessionDep`, `QueryFilter`, `Pagination`
- **Dependencies**: chassis-core, sqlalchemy
- **Protocols**: None (generic CRUD, business extends via inheritance)

### chassis-auth

Authentication and authorization.

- **Provides**: `setup_auth()`, `AuthProvider` Protocol, OAuth flow handlers
- **Dependencies**: chassis-core
- **Protocols**: `AuthProvider` — business implements for WeChat, Google, etc.
- **Built-in providers**: Google, GitHub (extensible)

### chassis-cache

Caching abstraction with automatic invalidation.

- **Provides**: `setup_cache()`, `CacheBackend` Protocol, `@cached` decorator,
  `@invalidates_on` decorator
- **Dependencies**: chassis-core
- **Protocols**: `CacheBackend` — business can provide custom backend
- **Built-in backends**: Redis, InMemory

### chassis-admin

Auto-generated admin panel for viewing and editing data.

- **Provides**: `create_admin_app()`, mountable sub-application
- **Dependencies**: chassis-core, chassis-repo
- **Protocols**: `AdminAuthProvider` — business implements admin authentication

### chassis-security

Security middleware and input sanitization.

- **Provides**: `setup_security()`, CORS, CSP, HSTS, CSRF, rate limiting
- **Dependencies**: chassis-core
- **Protocols**: None (configured via `setup_security()` options)

### chassis-storage

File storage abstraction.

- **Provides**: `StorageBackend` Protocol, local and S3 backends
- **Dependencies**: chassis-core
- **Protocols**: `StorageBackend` — business can provide custom backend

## Dependency Graph

```
chassis-core          (foundation: config, DI, exceptions)
  ├── chassis-repo    (generic CRUD, requires core)
  ├── chassis-auth    (OAuth providers, requires core)
  ├── chassis-cache   (caching, requires core)
  ├── chassis-security (middleware, requires core)
  ├── chassis-storage (file storage, requires core)
  └── chassis-admin   (admin panel, requires core + repo)
```

No circular dependencies. Each module depends only on `chassis-core` (plus
`chassis-repo` for admin).

## API Terminology

### Business Project Structure

A typical business project:

```
my-business/
├── pyproject.toml
│   dependencies = [
│       "chassis-core",
│       "chassis-repo",
│       "chassis-auth[wechat]",
│   ]
├── src/
│   ├── models.py          # SQLAlchemy models
│   ├── routes/
│   │   ├── orders.py      # Business routes
│   │   └── products.py
│   ├── providers/
│   │   └── wechat.py      # Implements AuthProvider Protocol
│   └── main.py
└── tests/
```

### main.py pattern

```python
from fastapi import FastAPI
from chassis_core.app import setup_security
from chassis_repo.session import setup_repo, SessionDep
from chassis_auth.manager import setup_auth

from .providers.wechat import WeChatProvider
from .routes import orders, products

app = FastAPI()

# Chassis: non-business setup
setup_security(app, cors_origins=["https://shop.example.com"])
setup_repo(app, database_url="postgresql://localhost/shop")
setup_auth(app, providers=[WeChatProvider()])

# Business: routes
app.include_router(orders.router)
app.include_router(products.router)
```

## Important Terminology Notes

- "Chassis" not "framework" or "platform" — it's a library chassis
- "Module" not "service" — each chassis-* is a Python package, not a deployable
- "Business project" not "tenant" or "application" — there is no platform
- "Protocol" for contracts, "ABC" for base classes with shared logic
- "Setup function" not "installer" or "initializer"

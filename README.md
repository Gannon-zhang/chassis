# Chassis

A modular backend chassis for Python. Provides all the non-business
capabilities your FastAPI project needs — auth, caching, repository layer,
admin panel, security, file storage — as independently installable packages.

```
                    ┌──────────────────────────┐
                    │     Business Project      │
                    │  (FastAPI app, your code)  │
                    │                          │
                    │  models.py   routes.py    │
                    │  providers.py             │
                    └──────────┬───────────────┘
                               │ imports
            ┌──────────────────┼──────────────────┐
            │                  │                  │
    ┌───────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
    │ chassis-auth │  │ chassis-repo │  │chassis-cache │  ...
    └──────────────┘  └──────────────┘  └──────────────┘
            │                  │                  │
            └──────────────────┼──────────────────┘
                               │
                      ┌────────▼────────┐
                      │   chassis-core   │
                      │  (config, DI)    │
                      └─────────────────┘
```

Chassis is a library, not a service. Your business project owns the FastAPI
app, the server process, and the database. Chassis plugs into it.

## Packages

| Package | Status | Description |
|---------|--------|-------------|
| [chassis-core](chassis/packages/core/) | Planned | Foundation — config, DI, exceptions |
| [chassis-repo](chassis/packages/repo/) | Planned | Typed generic CRUD repository |
| [chassis-auth](chassis/packages/auth/) | Planned | OAuth providers (WeChat, Google, ...) |
| [chassis-cache](chassis/packages/cache/) | Planned | Redis caching with auto-invalidation |
| [chassis-admin](chassis/packages/admin/) | Planned | Auto-generated admin panel |
| [chassis-security](chassis/packages/security/) | Planned | CORS, CSP, CSRF, rate limiting |
| [chassis-storage](chassis/packages/storage/) | Planned | File storage (local, S3) |

## Usage

```toml
# pyproject.toml — pick what you need
[project]
dependencies = [
    "chassis-core",
    "chassis-repo",
    "chassis-auth[wechat]",
    "chassis-cache[redis]",
]
```

```python
# main.py — chassis sets up, you write business logic
from fastapi import FastAPI
from chassis_core.app import setup_security
from chassis_repo.session import setup_repo, SessionDep
from chassis_auth.manager import setup_auth

from .providers import WeChatProvider
from .routes import orders, products

app = FastAPI()
setup_security(app)
setup_repo(app, database_url="postgresql://localhost/mydb")
setup_auth(app, providers=[WeChatProvider()])
app.include_router(orders.router)

# Your route uses chassis-provided dependencies
@orders.router.get("/orders")
async def list_orders(db: SessionDep):
    return await db.execute(select(Order))
```

## Philosophy

- **Library, not framework**: You own `main.py`. You start the server.
- **Protocols, not inheritance**: Override behavior by implementing Protocols.
- **Pick what you need**: Each `chassis-*` package is optional.
- **Strong types everywhere**: pyright strict mode. No `Any` without reason.
- **Real infrastructure in tests**: No mocking databases or Redis.

## Development

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (package manager)
- Node.js (for OpenSpec CLI)

### Setup

```bash
git clone <repo-url>
cd chassis

# Install chassis packages in dev mode
uv pip install -e chassis/packages/core
uv pip install -e chassis/packages/repo

# Install dev tools
uv pip install -r requirements-dev.txt

# Verify
make test    # 0 tests, should succeed
make lint    # All checks passed
make format  # All files formatted
```

### Workflow

1. `/opsx:propose "Feature description"` — create spec
2. Write tests (RED) → implement (GREEN) → refactor
3. `make test && make lint && make format`
4. Commit in English conventional format

See [CLAUDE.md](CLAUDE.md) for the full development constitution.
See [CONTEXT.md](CONTEXT.md) for the domain language reference.
See [docs/adr/](docs/adr/) for architecture decision records.

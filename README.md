# Chassis

[中文文档](README_zh.md)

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

| Package | Status | Tests | Description |
|---------|--------|-------|-------------|
| [chassis-core](chassis/packages/core/) | Implemented | 61 | Foundation — config, DI, exceptions, security |
| [chassis-repo](chassis/packages/repo/) | Implemented | 50 | Typed generic CRUD repository |
| [chassis-auth](chassis/packages/auth/) | Implemented | 89 | OAuth + SMS (Aliyun/Tencent/Twilio) + Email (SMTP/SendGrid) + Mock |
| [chassis-cache](chassis/packages/cache/) | Implemented | 34 | @cached / @invalidates_on decorators, Redis |
| [chassis-admin](chassis/packages/admin/) | Implemented | 9 | Mountable admin panel, table viewer, auth |
| [chassis-storage](chassis/packages/storage/) | Implemented | 26 | File storage (Local + S3 compatible: AWS, MinIO, etc.) |

**Total: 269 tests**

## Usage

```toml
# pyproject.toml — pick what you need
[project]
dependencies = [
    "chassis-core",
    "chassis-repo",
    "chassis-auth[wechat,google,github,apple,microsoft]",
    "chassis-cache[redis]",
    "chassis-admin",
    "chassis-storage",
]
```

```python
# main.py — chassis sets up, you write business logic
from fastapi import FastAPI
from chassis_core.app import setup_security
from chassis_repo.session import setup_repo, SessionDep
from chassis_auth.manager import setup_auth
from chassis_cache.decorators import cached, invalidates_on
from chassis_cache.setup import setup_cache
from chassis_admin.app import create_admin_app, AdminAuthConfig
from chassis_storage.setup import setup_storage

from .providers import WeChatProvider
from .routes import orders, products

app = FastAPI()
setup_security(app, cors_origins=["https://shop.example.com"])
setup_repo(database_url="postgresql://localhost/mydb")
setup_auth(app, providers=[WeChatProvider()])

cache = setup_cache()  # Redis if configured, else InMemory
storage = setup_storage()  # Local or S3

admin_app = create_admin_app(
    models={"orders": Order, "products": Product},
    auth=AdminAuthConfig(username="admin", password="..."),
)
app.mount("/admin", admin_app)
app.include_router(orders.router)

@orders.router.get("/orders")
@cached(ttl=60, namespace="orders", manager=cache)
async def list_orders(db: SessionDep):
    return await db.execute(select(Order))

@orders.router.put("/orders/{id}")
@invalidates_on(namespace="orders", manager=cache, key="orders:{id}")
async def update_order(id: str, data: dict, db: SessionDep):
    ...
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

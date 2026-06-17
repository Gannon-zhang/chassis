# my-baas

A microservices-based Backend-as-a-Service platform.

## Architecture

```
                         ┌─────────────┐
                         │   Clients   │
                         └──────┬──────┘
                                │ HTTPS
                         ┌──────▼──────┐
                         │   Gateway   │  (Authentication, Routing)
                         │   Service   │
                         └──────┬──────┘
                                │ Internal HTTP
            ┌───────────────────┼───────────────────┐
            │                   │                   │
    ┌───────▼───────┐   ┌──────▼───────┐   ┌──────▼───────┐
    │   Database    │   │     Auth     │   │   Storage    │  ...
    │   Service     │   │   Service    │   │   Service    │
    └───────┬───────┘   └──────┬───────┘   └──────┬───────┘
            │                   │                   │
      ┌─────▼─────┐      ┌─────▼─────┐      ┌─────▼─────┐
      │  SQLite / │      │  SQLite / │      │  Local /  │
      │ Postgres  │      │  Postgres │      │   S3      │
      └───────────┘      └───────────┘      └───────────┘
```

Each box is independently deployable. Services share NO databases.
All code is in a single monorepo.

## Services

| Service | Status | Description |
|---------|--------|-------------|
| Gateway | Planned | API Gateway — public entry point |
| Database | Planned | Collection & document management |
| Auth | Future | Authentication & API keys |
| Storage | Future | File storage & serving |
| Functions | Future | Serverless function execution |

## Tech Stack

- **Language**: Python 3.12+
- **HTTP Framework**: FastAPI
- **Validation**: Pydantic v2
- **Testing**: pytest + pytest-asyncio
- **Linting/Formatting**: ruff
- **Type Checking**: pyright
- **Containerization**: Docker + Docker Compose
- **Database (dev)**: SQLite
- **Database (prod)**: PostgreSQL

## Getting Started

### Prerequisites

- Python 3.12+
- Docker Desktop (for running services)
- Make

### Setup

```bash
# Clone the repository
git clone <repo-url>
cd my-baas

# Create and activate virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install all dependencies
make install

# Run tests
make test

# Start services
make up
```

### Development Workflow

1. Every feature starts with a plan (written by AI, reviewed by human).
2. Implementation follows strict TDD: RED → GREEN → REFACTOR.
3. All tests must pass, linting must be clean, types must check.
4. Changes are reviewed before merging.

See [`CLAUDE.md`](CLAUDE.md) for the full development constitution.
See [`CONTEXT.md`](CONTEXT.md) for the domain language reference.
See [`docs/adr/`](docs/adr/) for architecture decision records.

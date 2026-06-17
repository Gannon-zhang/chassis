# ADR-004: Library Mode — Business Owns the Application

## Status

Accepted

## Context

We must decide the integration model: does Chassis own the FastAPI app
(framework model, like Django), or does the business project own it
(library model, like FastAPI middleware)?

## Decision

Chassis uses the **library model**. The business project creates and owns
the FastAPI app. Chassis provides `setup_*()` functions that configure the
app with middleware, dependency injection, and optional routers.

```python
# Business project's main.py
from fastapi import FastAPI
from chassis_core.app import setup_security
from chassis_auth.manager import setup_auth
from chassis_repo.session import setup_repo

app = FastAPI()
setup_security(app)
setup_repo(app, database_url="...")
setup_auth(app, providers=[MyProvider()])
app.include_router(my_business_routes)

# Business decides how to run
# uvicorn main:app --host 0.0.0.0 --port 8000
```

## Rationale

1. **Business controls the process**: The business project decides the
   server (Uvicorn, Gunicorn), port, workers, and lifecycle hooks.
2. **Composability**: Business can use other FastAPI libraries alongside
   Chassis. No "framework lock-in."
3. **Deployment flexibility**: The business project is a standard ASGI
   app, deployable anywhere.
4. **Testing simplicity**: Business tests create a FastAPI `TestClient`
   exactly as they would without Chassis.

## What Chassis NEVER Does

- Never calls `uvicorn.run()` or any server start command
- Never owns the application lifecycle
- Never assumes it's the only middleware in the stack
- Never imports from the business project

## Comparison

| | Framework Model (Django) | Library Model (Chassis) |
|---|---|---|
| Who creates the app? | Framework | Business project |
| Who starts the server? | `manage.py runserver` | `uvicorn main:app` |
| Customization | Settings, backends | Protocols, setup options |
| Composability | Limited (Django-only) | Full (any ASGI middleware) |

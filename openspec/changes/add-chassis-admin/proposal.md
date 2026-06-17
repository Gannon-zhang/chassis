## Why

Business projects need visibility into their data during development and
production. `chassis-admin` provides an auto-generated admin panel that mounts
as a sub-application on the FastAPI app. It discovers registered SQLAlchemy
models and provides table viewing, data editing, and basic CRUD operations
through a simple HTML interface.

## What Changes

- **New package**: `chassis-admin` — depends on `chassis-core` + `chassis-repo`
- **New capability**: `create_admin_app()` — creates a mountable sub-app with
  admin routes, templates, and authentication
- **New capability**: Table viewer — lists registered models, browses table
  data with pagination and search
- **New capability**: Data editor — view, create, edit, delete individual records
- **New capability**: Admin authentication — basic username/password via config

## Capabilities

### New Capabilities

- `admin-app`: `create_admin_app(models, auth_config)` returns a Starlette app
  mountable at any path. Auto-generates routes for table listing, data viewing,
  and record editing.
- `table-viewer`: HTML-rendered table browser with pagination (20 per page),
  column display, and navigation between tables.
- `admin-auth`: Simple session-based authentication via configured
  username/password. Protects all admin routes.

### Modified Capabilities

None.

## Impact

- Creates `chassis/packages/admin/src/chassis_admin/` with `app.py`, `router.py`,
  `auth.py`, `templates/`
- Depends on: `chassis-core`, `chassis-repo`, `jinja2`
- Templates use Jinja2 with minimal inline CSS (no static files needed)

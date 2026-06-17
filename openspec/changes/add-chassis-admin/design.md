## Context

`chassis-admin` provides a Django-admin-like interface as a mountable
sub-application. It uses Jinja2 templates for server-rendered HTML — no
JavaScript build step, no npm, no CDN.

Constraints:
- Must mount as sub-app: `app.mount("/admin", create_admin_app(...))`
- Real SQLite in tests (ADR-006)
- Model discovery via Python list (explicit registration, not import scanning)
- Minimal CSS, no JS framework

## Goals / Non-Goals

**Goals:**
- Mountable sub-app with own routes and auth
- List registered models with record count
- Browse table data with pagination
- View/edit/delete individual records
- Basic auth (username/password)
- Jinja2 templates, no static files

**Non-Goals:**
- Model auto-discovery (import scanning)
- Custom admin actions
- Filtering or search in v1 (just paginated listing)
- Image/file field support
- Permission system beyond single admin user

## Decisions

### Decision 1: Explicit model registration

```python
from chassis_admin import create_admin_app
from myapp.models import User, Order, Product

admin_app = create_admin_app(
    models={"users": User, "orders": Order, "products": Product},
    auth=AdminAuthConfig(username="admin", password="secret"),
)
app.mount("/admin", admin_app)
```

Business projects explicitly register models with a display name. This avoids
the complexity of import scanning and gives businesses control over what's
exposed.

### Decision 2: Jinja2 templates with inline styles

Templates are loaded from `chassis_admin/templates/` via Jinja2 `PackageLoader`.
No CSS files, no static file serving. All styling is minimal inline CSS.
This keeps deployment simple — no need to configure static file mounts.

### Decision 3: Session-based auth with signed cookies

Admin login creates a signed session cookie. All admin routes check for a valid
session. The secret is derived from the auth config. Simple, no database required.

### Decision 4: Generic CRUD via BaseRepository

The admin uses `BaseRepository[T]` from `chassis-repo` for data operations.
Each registered model gets a `BaseRepository` instance created with the
session from `SessionDep`.

## Risks / Trade-offs

- [Risk] Inline CSS limits visual quality
  → Mitigation: v1 goal is functionality, not beauty. CSS can be improved
  iteratively.
- [Risk] No search/filter in v1 makes large tables hard to use
  → Mitigation: Pagination at 20 per page. Search added in v2.
- [Risk] Single admin user limits multi-user scenarios
  → Mitigation: Acceptable for v1. Multi-user/permission system in v2.

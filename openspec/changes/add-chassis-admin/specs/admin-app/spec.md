## ADDED Requirements

### Requirement: create_admin_app returns a mountable Starlette app

The system SHALL provide `create_admin_app(*, models, auth)` that returns a
Starlette `Router` (or `FastAPI` instance) mountable as a sub-application.

#### Scenario: App is mountable

- **WHEN** `app.mount("/admin", create_admin_app(models={...}, auth=...))` is used
- **THEN** visiting `/admin/` shows the admin dashboard

### Requirement: Admin dashboard lists registered models

The system SHALL render a dashboard page at `/admin/` that lists all
registered models with their display names and record counts.

#### Scenario: Dashboard shows models

- **WHEN** models `{"users": User, "orders": Order}` are registered and 5 Users, 10 Orders exist
- **THEN** the dashboard shows "Users (5)" and "Orders (10)" as clickable links

### Requirement: Table viewer shows paginated data

The system SHALL provide a table view at `/admin/{model_name}/` that displays
data in an HTML table with 20 rows per page.

#### Scenario: Table view with data

- **WHEN** visiting `/admin/users/` with 25 users in the database
- **THEN** page 1 shows 20 rows, with "Next" link to page 2

### Requirement: Record detail view

The system SHALL provide a record detail page at `/admin/{model_name}/{id}/`
that displays all columns and values for a single record.

#### Scenario: Record detail

- **WHEN** visiting `/admin/users/abc-123/`
- **THEN** the page shows all column names and values for user abc-123

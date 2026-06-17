## ADDED Requirements

### Requirement: Admin auth protects all routes

The system SHALL require authentication for all admin routes. Unauthenticated
users SHALL be redirected to a login page.

#### Scenario: Unauthenticated access redirects to login

- **WHEN** visiting `/admin/` without a valid session
- **THEN** the response is a 302 redirect to `/admin/login`

#### Scenario: Login with valid credentials

- **WHEN** POST to `/admin/login` with correct username and password
- **THEN** a signed session cookie is set and user is redirected to `/admin/`

#### Scenario: Login with invalid credentials

- **WHEN** POST to `/admin/login` with incorrect credentials
- **THEN** the login page is re-rendered with an error message

### Requirement: Logout clears session

The system SHALL provide a logout endpoint that clears the session cookie.

#### Scenario: Logout

- **WHEN** visiting `/admin/logout` with a valid session
- **THEN** the session cookie is cleared and user is redirected to login

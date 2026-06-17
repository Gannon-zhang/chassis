## Why

Every business project needs authentication. OAuth flows (WeChat, Google, GitHub)
follow the same redirect→callback→token-exchange pattern but differ in API details.
`chassis-auth` provides the orchestration layer and a `AuthProvider` Protocol
that business projects implement per-provider. Business code focuses on the
provider-specific API, not the OAuth state machine.

## What Changes

- **New package**: `chassis-auth` — depends on `chassis-core`
- **New capability**: `AuthProvider` Protocol — contract for OAuth provider
  implementations (authorize URL, exchange code, refresh token, get user info)
- **New capability**: `AuthManager` — orchestrates OAuth flow across registered
  providers, manages state tokens, handles callbacks
- **New capability**: `setup_auth()` — registers auth routes (`/auth/{provider}/login`,
  `/auth/{provider}/callback`) and middleware on a FastAPI app
- **New capability**: Built-in `GoogleProvider` reference implementation
- **New capability**: Session/token models — `TokenPair`, `UserInfo`, `AuthState`

## Capabilities

### New Capabilities

- `auth-provider-protocol`: `AuthProvider` Protocol with methods for
  `get_authorization_url`, `exchange_code`, `refresh_token`, `get_user_info`.
  Business projects implement this for each OAuth provider.
- `auth-manager`: `AuthManager` class that holds registered providers,
  generates state tokens, validates callbacks, and orchestrates the full
  OAuth flow.
- `auth-routes`: `setup_auth(app, providers=[...])` registers
  `/auth/{provider}/login` (redirect) and `/auth/{provider}/callback`
  (code exchange) routes on the FastAPI app. Business provides a `on_auth_success`
  callback to handle successful authentication.
- `auth-models`: `TokenPair` (access + refresh), `UserInfo` (provider-agnostic
  user profile), `AuthState` (OAuth state parameter).

### Modified Capabilities

None.

## Impact

- Creates `chassis/packages/auth/src/chassis_auth/` with `protocols.py`,
  `manager.py`, `models.py`, `routes.py`
- Depends on: `chassis-core` (FastAPI, Pydantic, exceptions)
- Provider implementations (WeChat, GitHub) are business code — only Google
  is built-in as a reference
- Uses real HTTP requests in tests (ADR-006) via httpx to a local test server

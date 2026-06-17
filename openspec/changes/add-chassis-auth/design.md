## Context

`chassis-auth` is the authentication module. It depends only on `chassis-core`
(FastAPI, Pydantic, exceptions). Business projects implement `AuthProvider`
for each OAuth provider they need.

Constraints:
- Protocol-based: business owns provider implementations
- One built-in provider (Google) as reference
- No session storage — business decides where to store tokens
- Stateless OAuth flow with signed state parameter
- All types strictly annotated (ADR-007)

## Goals / Non-Goals

**Goals:**
- `AuthProvider` Protocol with 4 methods
- `AuthManager` orchestrating OAuth flow
- `setup_auth()` registering routes on FastAPI
- Token models: `TokenPair`, `UserInfo`, `AuthState`
- Built-in `GoogleProvider` (reference implementation)
- Tests with real HTTP via TestClient

**Non-Goals:**
- JWT creation/validation (business responsibility)
- Token storage (business owns the database)
- Session management
- WeChat/GitHub built-in providers (business implements)
- User registration or password-based auth

## Decisions

### Decision 1: Protocol, not ABC

`AuthProvider` is a `typing.Protocol` — structural subtyping. Business projects
don't need to inherit; they just need to satisfy the interface.

**Rationale**: Protocols are more flexible than ABCs. A business project can
implement `AuthProvider` without importing from chassis-auth at all (structural
typing). This is the Pythonic way to define interfaces.

### Decision 2: AuthManager orchestrates, doesn't store

```python
class AuthManager:
    def register(self, name: str, provider: AuthProvider) -> None: ...
    def get_authorization_url(self, name: str, redirect_uri: str) -> str: ...
    async def exchange(self, name: str, code: str, redirect_uri: str) -> TokenPair: ...
```

`AuthManager` is a pure orchestrator. It doesn't store tokens, sessions, or
user data. Business projects handle persistence.

**Rationale**: Separation of concerns. Chassis provides OAuth mechanics;
business owns data.

### Decision 3: State parameter is HMAC-signed

OAuth state parameter prevents CSRF. `AuthManager` generates a signed state
token and validates it on callback. Uses `hmac` from stdlib with a secret
configured via `ChassisConfig`.

**Rationale**: Stateless state validation means no database needed for
OAuth flow. The secret is the only state the business needs to configure.

### Decision 4: GoogleProvider as built-in reference

```python
class GoogleProvider:
    def __init__(self, client_id: str, client_secret: str) -> None: ...
    def get_authorization_url(self, redirect_uri: str, state: str) -> str: ...
    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair: ...
    async def refresh_token(self, refresh_token: str) -> TokenPair | None: ...
    async def get_user_info(self, access_token: str) -> UserInfo: ...
```

Uses Google's OpenID Connect endpoints. Requires `httpx` for async HTTP.
Business projects use this as a template for other providers.

## Risks / Trade-offs

- [Risk] HMAC-signed state exposes secret if leaked
  → Mitigation: Secret read from env var, never committed. Document rotation.
- [Risk] `httpx` dependency adds weight
  → Mitigation: Make it optional — only `GoogleProvider` needs it.
  `AuthProvider` Protocol is dependency-free.
- [Risk] OAuth callback URL must be registered with each provider
  → Mitigation: Document this clearly. Provide a configurable `redirect_uri`
  per provider.

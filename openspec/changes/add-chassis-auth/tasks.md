## 1. Auth models (auth-models spec)

- [ ] 1.1 Write tests for TokenPair — with/without refresh, defaults (RED)
- [ ] 1.2 Write tests for UserInfo — provider_id, email, name, raw (RED)
- [ ] 1.3 Write tests for AuthState — serialization, fields (RED)
- [ ] 1.4 Implement TokenPair, UserInfo, AuthState in `models.py` (GREEN)

## 2. AuthProvider Protocol (auth-provider-protocol spec)

- [ ] 2.1 Write tests for AuthProvider Protocol — structural subtyping, method signatures (RED)
- [ ] 2.2 Implement AuthProvider Protocol in `protocols.py` (GREEN)
- [ ] 2.3 Write tests for GoogleProvider — authorization URL, code exchange (RED)
- [ ] 2.4 Write tests for GoogleProvider — user info, token refresh (RED)
- [ ] 2.5 Implement GoogleProvider in `providers/google.py` (GREEN)

## 3. AuthManager (auth-manager spec)

- [ ] 3.1 Write tests for register/get_provider — duplicate name, unknown provider (RED)
- [ ] 3.2 Write tests for state token — generate, validate, expired, wrong provider (RED)
- [ ] 3.3 Write tests for get_authorization_url — includes state (RED)
- [ ] 3.4 Implement AuthManager in `manager.py` (GREEN)

## 4. Auth routes (auth-routes spec)

- [ ] 4.1 Write tests for login route — redirect, unknown provider (RED)
- [ ] 4.2 Write tests for callback route — success, invalid state, invalid code (RED)
- [ ] 4.3 Implement setup_auth and route handlers in `routes.py` (GREEN)

## 5. Integration verification

- [ ] 5.1 Run full test suite — all tests pass, coverage >= 90%
- [ ] 5.2 Run ruff check and ruff format — all pass
- [ ] 5.3 Run pyright strict mode — no errors
- [ ] 5.4 Verify import: `from chassis_auth import AuthProvider, AuthManager, setup_auth, TokenPair`

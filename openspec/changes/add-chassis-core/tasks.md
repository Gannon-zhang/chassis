## 1. ChassisConfig (chassis-config spec)

- [ ] 1.1 Write tests for ChassisConfig — env reading, defaults, validation, extensibility (RED)
- [ ] 1.2 Implement ChassisConfig in `chassis/packages/core/src/chassis_core/config.py` (GREEN)
- [ ] 1.3 Refactor: verify types, docstrings, pyright strict passes

## 2. ChassisException hierarchy (chassis-exceptions spec)

- [ ] 2.1 Write tests for ChassisException base class — code, message, details (RED)
- [ ] 2.2 Write tests for exception subclasses — NotFoundError, ValidationError, etc. (RED)
- [ ] 2.3 Implement ChassisException hierarchy in `chassis/packages/core/src/chassis_core/exceptions.py` (GREEN)
- [ ] 2.4 Write tests for `register_exception_handlers` — JSON envelope, 404/422/500 rendering (RED)
- [ ] 2.5 Implement `register_exception_handlers` in exceptions.py (GREEN)
- [ ] 2.6 Refactor: verify all error codes match CONTEXT.md envelope format

## 3. Security middleware (chassis-security spec)

- [ ] 3.1 Write tests for CORS setup — allowed origins, blocked origins, None=skip (RED)
- [ ] 3.2 Write tests for CSP middleware — header presence, configurable directives (RED)
- [ ] 3.3 Write tests for HSTS middleware — max-age header, HTTPS-only (RED)
- [ ] 3.4 Write tests for rate limiting — within limit, exceeded limit, 429 response (RED)
- [ ] 3.5 Write tests for middleware ordering — CORS → CSP → HSTS → Rate Limit (RED)
- [ ] 3.6 Implement `setup_security()` and all config models in `chassis/packages/core/src/chassis_core/app.py` (GREEN)
- [ ] 3.7 Refactor: verify middleware order, type annotations, docstrings

## 4. Dependency injection (chassis-di spec)

- [ ] 4.1 Write tests for `get_redis` — connection, close, unavailable, unconfigured (RED)
- [ ] 4.2 Write tests for `RedisDep` type alias — FastAPI compatibility (RED)
- [ ] 4.3 Implement `get_redis`, `RedisDep` in `chassis/packages/core/src/chassis_core/di.py` (GREEN)
- [ ] 4.4 Refactor: verify Annotated pattern, type annotations, error handling

## 5. Integration verification

- [ ] 5.1 Run full test suite — all tests pass, coverage >= 90%
- [ ] 5.2 Run ruff check and ruff format — all pass
- [ ] 5.3 Run pyright strict mode — no errors
- [ ] 5.4 Verify import works: `from chassis_core import ChassisConfig, ChassisException, setup_security, RedisDep`

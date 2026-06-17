## ADDED Requirements

### Requirement: setup_security registers CORS middleware

The system SHALL provide `setup_security(app, cors=CorsConfig(...))` that
registers CORS middleware on the FastAPI app with configurable origins, methods,
and headers.

#### Scenario: CORS allows configured origins

- **WHEN** `setup_security(app, cors=CorsConfig(allow_origins=["https://example.com"]))` is called
- **THEN** requests from `https://example.com` receive `Access-Control-Allow-Origin: https://example.com`

#### Scenario: CORS blocks unconfigured origins

- **WHEN** CORS is configured with `allow_origins=["https://example.com"]`
- **THEN** requests from `https://evil.com` do NOT receive `Access-Control-Allow-Origin`

#### Scenario: CORS not registered when cors is None

- **WHEN** `setup_security(app)` is called without `cors` argument
- **THEN** no CORS middleware is registered and all origins are allowed (default FastAPI behavior)

### Requirement: setup_security registers CSP headers

The system SHALL provide content security policy middleware when `csp=CspConfig(...)` is passed.

#### Scenario: CSP header is set on all responses

- **WHEN** `setup_security(app, csp=CspConfig(default_src=["'self'"]))` is called
- **THEN** all responses include `Content-Security-Policy: default-src 'self'`

### Requirement: setup_security registers HSTS headers

The system SHALL provide HTTP Strict Transport Security middleware when `hsts=HstsConfig(...)` is passed.

#### Scenario: HSTS header is set with max-age

- **WHEN** `setup_security(app, hsts=HstsConfig(max_age=31536000))` is called
- **THEN** all HTTPS responses include `Strict-Transport-Security: max-age=31536000`

### Requirement: setup_security registers rate limiting

The system SHALL provide in-memory rate limiting middleware when `rate_limit=RateLimitConfig(...)` is passed.

#### Scenario: Requests within limit succeed

- **WHEN** rate limit is configured to 10 requests per minute
- **THEN** the 10th request from the same IP within a minute succeeds

#### Scenario: Requests exceeding limit are rejected

- **WHEN** rate limit is configured to 10 requests per minute
- **THEN** the 11th request from the same IP within a minute receives HTTP 429 with error code `"RATE_LIMITED"`

### Requirement: Security middleware order is deterministic

The system SHALL register middleware in the order: CORS → CSP → HSTS → Rate Limit.
This order MUST be documented and invariant.

#### Scenario: Middleware order is preserved

- **WHEN** `setup_security(app, cors=..., csp=..., hsts=..., rate_limit=...)` is called with all options
- **THEN** CORS processes requests first, followed by CSP, HSTS, then rate limiting

## ADDED Requirements

### Requirement: ChassisException base class

The system SHALL provide a `ChassisException` base class that extends `Exception`
and carries `code: str`, `message: str`, and `details: dict[str, object] | None`.

#### Scenario: Exception carries error code and message

- **WHEN** `ChassisException(code="TEST_ERROR", message="Something went wrong")` is raised
- **THEN** `exc.code` returns `"TEST_ERROR"` and `exc.message` returns `"Something went wrong"`

#### Scenario: Exception details are optional

- **WHEN** `ChassisException(code="TEST_ERROR", message="Something went wrong")` is raised without details
- **THEN** `exc.details` returns `None`

### Requirement: Exception hierarchy provides common error types

The system SHALL provide `NotFoundError`, `ValidationError`, `UnauthorizedError`,
`ForbiddenError`, `ConflictError`, and `InternalError` as subclasses of `ChassisException`.

#### Scenario: NotFoundError has 404 HTTP status

- **WHEN** `NotFoundError(message="User not found")` is raised
- **THEN** the exception has code `"NOT_FOUND"` and can be mapped to HTTP 404

#### Scenario: ValidationError carries field-level details

- **WHEN** `ValidationError(message="Invalid input", details={"field": "email", "reason": "invalid format"})` is raised
- **THEN** `exc.details` contains the field-level error information

### Requirement: FastAPI exception handler renders error response envelope

The system SHALL provide a `register_exception_handlers(app: FastAPI)` function
that catches `ChassisException` and renders it as the standard error envelope
defined in CONTEXT.md.

#### Scenario: ChassisException renders as JSON error envelope

- **WHEN** a route raises `NotFoundError(message="Collection 'abc' not found", details={"collection_id": "abc"})`
- **THEN** the HTTP response has status 404 and body:
  ```json
  {
    "error": {
      "code": "NOT_FOUND",
      "message": "Collection 'abc' not found",
      "details": {"collection_id": "abc"}
    }
  }
  ```

#### Scenario: Unhandled exceptions get 500 InternalError response

- **WHEN** a route raises an unexpected `ValueError` (not a ChassisException)
- **THEN** the HTTP response has status 500 and body contains code `"INTERNAL_ERROR"`

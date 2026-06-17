# Spec: [Capability Name]

## Metadata

- **Capability**: [e.g., database-service]
- **Version**: [e.g., v1]
- **Status**: Draft | Approved | Implemented | Archived
- **Author**: Claude Code
- **Created**: [YYYY-MM-DD]
- **Approved**: [YYYY-MM-DD]

## User Stories

### US-001: [Title]

**As a** [role]
**I want** [action]
**So that** [benefit]

### US-002: [Title]

**As a** [role]
**I want** [action]
**So that** [benefit]

## API Contract

### Endpoints

#### `POST /api/v1/[resource]`

**Description**: [What this endpoint does]

**Request**:
```json
{
  "field": "value"
}
```

**Response** (201 Created):
```json
{
  "data": {
    "id": "uuid",
    "field": "value",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

**Error Responses**:

| Code | Scenario |
|------|----------|
| 400 | Invalid request body |
| 409 | Resource already exists |
| 500 | Internal server error |

### Request/Response Schemas

```python
class CreateResourceRequest(BaseModel):
    field: str

class ResourceResponse(BaseModel):
    id: UUID
    field: str
    created_at: datetime
```

## Data Model

### Entity: [EntityName]

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID | yes | Unique identifier |
| tenant_id | UUID | yes | Owning tenant |
| name | str | yes | Human-readable name |
| created_at | datetime | yes | Creation timestamp |
| updated_at | datetime | yes | Last update timestamp |

### Constraints

- [Entity] name must be unique within the parent scope.
- [Entity] cannot be deleted if it contains child resources.

## Error Scenarios

### E-001: [Resource] Not Found

- **When**: Client requests a resource that does not exist.
- **Response**: 404 with error code `[RESOURCE]_NOT_FOUND`.

### E-002: Duplicate [Resource] Name

- **When**: Client creates a resource with a name that already exists in the same scope.
- **Response**: 409 with error code `DUPLICATE_[RESOURCE]_NAME`.

## Acceptance Criteria

### AC-001: [Title]

**Given** [precondition]
**When** [action]
**Then** [expected outcome]

### AC-002: [Title]

**Given** [precondition]
**When** [action]
**Then** [expected outcome]

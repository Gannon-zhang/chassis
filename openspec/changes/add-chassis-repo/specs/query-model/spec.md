## ADDED Requirements

### Requirement: QueryFilter supports equality and comparison operators

The system SHALL provide a `QueryFilter` model with `field: str`, `op: Literal["eq", "neq", "gt", "gte", "lt", "lte", "in", "like"]`, and `value: object`.

#### Scenario: Equality filter

- **WHEN** `QueryFilter(field="status", op="eq", value="active")` is applied
- **THEN** only rows where `status = "active"` are returned

#### Scenario: Greater-than filter

- **WHEN** `QueryFilter(field="age", op="gte", value=18)` is applied
- **THEN** only rows where `age >= 18` are returned

#### Scenario: IN filter

- **WHEN** `QueryFilter(field="status", op="in", value=["active", "pending"])` is applied
- **THEN** only rows where `status IN ("active", "pending")` are returned

### Requirement: Sort supports multi-field ordering

The system SHALL provide a `Sort` model with `field: str` and `direction: Literal["asc", "desc"]`.

#### Scenario: Single field ascending sort

- **WHEN** `Sort(field="created_at", direction="asc")` is applied
- **THEN** results are ordered by `created_at` ascending

#### Scenario: Multi-field sort

- **WHEN** `[Sort(field="status", direction="asc"), Sort(field="created_at", direction="desc")]` is applied
- **THEN** results are ordered first by status ascending, then by created_at descending

### Requirement: Pagination is 1-indexed with configurable page size

The system SHALL provide a `Pagination` model with `page: int` (>=1, default 1) and `per_page: int` (1-100, default 20).

#### Scenario: Default pagination

- **WHEN** `Pagination()` is used
- **THEN** page=1, per_page=20

#### Scenario: Custom pagination

- **WHEN** `Pagination(page=3, per_page=10)` is used
- **THEN** the query returns items 21-30

#### Scenario: per_page capped at 100

- **WHEN** `Pagination(per_page=100)` is constructed
- **THEN** the value is accepted (at the upper bound)

### Requirement: PaginatedResult wraps data with metadata

The system SHALL provide a `PaginatedResult[T]` generic model with `items: list[T]`, `total: int`, `page: int`, `per_page: int`, and `pages: int`.

#### Scenario: PaginatedResult computes total pages

- **WHEN** 25 items exist with per_page=10
- **THEN** `PaginatedResult` has total=25, page=1, per_page=10, pages=3

#### Scenario: PaginatedResult items are typed

- **WHEN** `PaginatedResult[User]` is used
- **THEN** `result.items` is typed as `list[User]`

## ADDED Requirements

### Requirement: BaseRepository is generic over SQLAlchemy models

The system SHALL provide `BaseRepository[T]` parameterized by a SQLAlchemy
`DeclarativeBase` subclass. All CRUD methods SHALL be typed to return the
model type `T` or `list[T]`.

#### Scenario: Repository is parameterized with a model type

- **WHEN** a business project defines `class UserRepo(BaseRepository[User]): ...`
- **THEN** `UserRepo(session).get_by_id(id)` returns `User | None`
- **AND** `UserRepo(session).list()` returns `PaginatedResult[User]`

### Requirement: get_by_id retrieves a single entity by primary key

The system SHALL provide `get_by_id(id: object) -> T | None` that queries
by primary key. Returns `None` if no entity exists with the given ID.

#### Scenario: Entity exists

- **WHEN** a User with id=1 exists in the database
- **THEN** `repo.get_by_id(1)` returns the User instance

#### Scenario: Entity does not exist

- **WHEN** no User with id=999 exists in the database
- **THEN** `repo.get_by_id(999)` returns `None`

### Requirement: list returns paginated results with filters and sorting

The system SHALL provide `list(filters, sort, pagination) -> PaginatedResult[T]`
that returns a page of results with metadata.

#### Scenario: List with default pagination

- **WHEN** 25 Users exist and `repo.list()` is called without arguments
- **THEN** the result contains 20 items (default per_page), page=1, total=25

#### Scenario: List with custom pagination

- **WHEN** `repo.list(pagination=Pagination(page=2, per_page=10))` is called
- **THEN** the result contains items 11-20 and meta shows page=2, per_page=10

#### Scenario: List with filter

- **WHEN** `repo.list(filters=[QueryFilter(field="status", op="eq", value="active")])` is called
- **THEN** only Users where `status == "active"` are returned

#### Scenario: List with sort

- **WHEN** `repo.list(sort=[Sort(field="created_at", direction="desc")])` is called
- **THEN** results are ordered by `created_at` descending

#### Scenario: Empty list when no entities exist

- **WHEN** no Users exist in the database
- **THEN** `repo.list()` returns an empty list with total=0

### Requirement: create inserts a new entity

The system SHALL provide `create(data: dict[str, object]) -> T` that inserts
a new row and returns the created entity.

#### Scenario: Create with valid data

- **WHEN** `repo.create({"name": "Alice", "email": "alice@example.com"})` is called
- **THEN** a new User is inserted with the given fields
- **AND** the returned User has an auto-generated `id`

### Requirement: update modifies an existing entity

The system SHALL provide `update(id: object, data: dict[str, object]) -> T`
that updates fields on an existing row. Returns the updated entity.

#### Scenario: Update existing entity

- **WHEN** a User with id=1 exists and `repo.update(1, {"name": "Bob"})` is called
- **THEN** the User's name is changed to "Bob" and `updated_at` is refreshed

#### Scenario: Update non-existent entity raises NotFoundError

- **WHEN** no User with id=999 exists and `repo.update(999, {"name": "Bob"})` is called
- **THEN** a `NotFoundError` (from chassis-core) is raised

### Requirement: delete removes an entity

The system SHALL provide `delete(id: object) -> bool` that removes a row.
Returns `True` if the entity was deleted, `False` if it didn't exist.

#### Scenario: Delete existing entity

- **WHEN** a User with id=1 exists and `repo.delete(1)` is called
- **THEN** the User is removed from the database and the method returns `True`

#### Scenario: Delete non-existent entity returns False

- **WHEN** no User with id=999 exists and `repo.delete(999)` is called
- **THEN** the method returns `False` (no error raised)

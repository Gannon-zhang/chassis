# ADR-005: Generic Repository Pattern

## Status

Accepted

## Context

Business projects need CRUD operations on their data models. Writing the
same `create()`, `get_by_id()`, `list()`, `update()`, `delete()` for every
model is boilerplate. Chassis should provide a generic repository that
handles standard CRUD, letting business code focus on custom queries.

## Decision

Chassis provides `BaseRepository[T]` — a generic, typed repository class
parameterized by the SQLAlchemy model. Business projects inherit from it
to add custom queries.

```python
from chassis_repo.base import BaseRepository
from sqlalchemy.ext.asyncio import AsyncSession

class OrderRepository(BaseRepository[Order]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Order)

    # Business-specific queries go here
    async def find_by_status(self, status: str) -> list[Order]:
        stmt = select(Order).where(Order.status == status)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    # Standard CRUD is inherited:
    #   get_by_id(id) -> Order | None
    #   list(filters, sort, page, per_page) -> PaginatedResult[Order]
    #   create(data) -> Order
    #   update(id, data) -> Order
    #   delete(id) -> bool
```

### Session Management

The session is provided via FastAPI's dependency injection:

```python
from chassis_repo.session import SessionDep

@router.get("/orders")
async def list_orders(db: SessionDep) -> list[OrderResponse]:
    repo = OrderRepository(db)
    result = await repo.list()
    return [OrderResponse.model_validate(o) for o in result.items]
```

`SessionDep = Annotated[AsyncSession, Depends(get_session)]`, where
`get_session` is configured by `setup_repo(app, database_url="...")`.

### Query Filtering

Chassis provides a `QueryFilter` type for structured querying:

```python
from chassis_repo.filters import QueryFilter, Sort, Pagination

result = await repo.list(
    filters=[QueryFilter(field="status", op="eq", value="shipped")],
    sort=[Sort(field="created_at", direction="desc")],
    pagination=Pagination(page=1, per_page=20),
)
```

## Rationale

1. **Eliminates boilerplate**: Standard CRUD is inherited, not rewritten.
2. **Type-safe**: `BaseRepository[T]` ensures compile-time type checking.
3. **Extensible**: Business adds custom queries as methods.
4. **Testable**: Repository can be tested with real SQLite (ADR-006).

## What the Repository Layer Does NOT Do

- Does not hide SQL — business can call `self.session.execute()` for
  complex queries
- Does not manage transactions automatically (business controls `commit`)
- Does not generate migrations (Alembic handles that)

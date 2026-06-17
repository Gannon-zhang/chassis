from __future__ import annotations

from typing import TypeVar

from chassis_core.exceptions import NotFoundError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql.elements import ColumnElement

from chassis_repo.filters import PaginatedResult, Pagination, QueryFilter, Sort

T = TypeVar("T", bound=DeclarativeBase)

_OPERATOR_MAP: dict[str, str] = {
    "eq": "__eq__",
    "neq": "__ne__",
    "gt": "__gt__",
    "gte": "__ge__",
    "lt": "__lt__",
    "lte": "__le__",
    "in": "in_",
    "like": "like",
}


class BaseRepository[T]:
    """Generic repository with typed CRUD operations.

    Business projects subclass this and add custom query methods:

        class OrderRepo(BaseRepository[Order]):
            def __init__(self, session: AsyncSession) -> None:
                super().__init__(session, Order)

            async def find_by_status(self, status: str) -> list[Order]:
                stmt = select(Order).where(Order.status == status)
                result = await self.session.execute(stmt)
                return list(result.scalars().all())
    """

    def __init__(self, session: AsyncSession, model_class: type[T]) -> None:
        self.session: AsyncSession = session
        self.model_class: type[T] = model_class

    async def get_by_id(self, id: object) -> T | None:
        """Retrieve a single entity by primary key. Returns None if not found."""
        entity: T | None = await self.session.get(self.model_class, id)
        return entity

    async def list(
        self,
        *,
        filters: list[QueryFilter] | None = None,
        sort: list[Sort] | None = None,
        pagination: Pagination | None = None,
    ) -> PaginatedResult[T]:
        """List entities with optional filtering, sorting, and pagination."""
        if pagination is None:
            pagination = Pagination()

        conditions: list[ColumnElement[bool]] = self._build_filters(filters or [])
        count_stmt = select(func.count()).select_from(self.model_class)
        if conditions:
            count_stmt = count_stmt.where(*conditions)
        total_result = await self.session.execute(count_stmt)
        total: int = total_result.scalar_one()

        stmt = select(self.model_class)
        if conditions:
            stmt = stmt.where(*conditions)
        if sort:
            stmt = self._apply_sort(stmt, sort)
        stmt = stmt.offset(pagination.offset).limit(pagination.per_page)

        result = await self.session.execute(stmt)
        items: list[T] = list(result.scalars().all())

        return PaginatedResult[T](
            items=items,
            total=total,
            page=pagination.page,
            per_page=pagination.per_page,
        )

    async def create(self, data: dict[str, object]) -> T:
        """Create and return a new entity. Does NOT commit."""
        entity: T = self.model_class(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def update(self, id: object, data: dict[str, object]) -> T:
        """Update an existing entity. Raises NotFoundError if not found."""
        entity: T | None = await self.get_by_id(id)
        if entity is None:
            raise NotFoundError(
                message=f"{self.model_class.__name__} with id '{id}' not found",
                details={"id": str(id), "model": self.model_class.__name__},
            )
        for key, value in data.items():
            setattr(entity, key, value)
        await self.session.flush()
        return entity

    async def delete(self, id: object) -> bool:
        """Delete an entity by ID. Returns True if deleted, False if not found."""
        entity: T | None = await self.get_by_id(id)
        if entity is None:
            return False
        await self.session.delete(entity)
        await self.session.flush()
        return True

    def _build_filters(self, filters: list[QueryFilter]) -> list[ColumnElement[bool]]:
        conditions: list[ColumnElement[bool]] = []
        for f in filters:
            column = getattr(self.model_class, f.field)
            op_name: str = _OPERATOR_MAP.get(f.op, "__eq__")
            op = getattr(column, op_name)
            conditions.append(op(f.value))
        return conditions

    def _apply_sort(self, stmt: object, sort: list[Sort]) -> object:
        for s in sort:
            column = getattr(self.model_class, s.field)
            if s.direction == "desc":
                stmt = stmt.order_by(column.desc())  # type: ignore[union-attr]
            else:
                stmt = stmt.order_by(column.asc())  # type: ignore[union-attr]
        return stmt

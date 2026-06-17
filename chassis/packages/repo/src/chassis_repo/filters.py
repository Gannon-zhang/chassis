from __future__ import annotations

from typing import Literal, TypeVar

from pydantic import BaseModel, Field

FilterOp = Literal["eq", "neq", "gt", "gte", "lt", "lte", "in", "like"]
SortDirection = Literal["asc", "desc"]


class QueryFilter(BaseModel):
    """A single query filter with field, operator, and value."""

    field: str
    op: FilterOp
    value: object


class Sort(BaseModel):
    """Sort specification for a single field."""

    field: str
    direction: SortDirection = "asc"


class Pagination(BaseModel):
    """Pagination parameters. 1-indexed, per_page capped at 100."""

    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.per_page


T = TypeVar("T")


class PaginatedResult[T](BaseModel):
    """A page of results with pagination metadata."""

    model_config = {"arbitrary_types_allowed": True}

    items: list[T]
    total: int
    page: int
    per_page: int

    @property
    def pages(self) -> int:
        if self.total == 0:
            return 0
        return (self.total + self.per_page - 1) // self.per_page

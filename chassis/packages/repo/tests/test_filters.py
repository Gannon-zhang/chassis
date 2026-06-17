from __future__ import annotations

import pytest
from chassis_repo.filters import PaginatedResult, Pagination, QueryFilter, Sort
from pydantic import ValidationError


class TestQueryFilter:
    def test_equality_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="status", op="eq", value="active")
        assert f.field == "status"
        assert f.op == "eq"
        assert f.value == "active"

    def test_not_equal_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="status", op="neq", value="deleted")
        assert f.op == "neq"

    def test_greater_than_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="age", op="gt", value=18)
        assert f.op == "gt"

    def test_greater_than_or_equal_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="age", op="gte", value=18)
        assert f.op == "gte"

    def test_less_than_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="age", op="lt", value=65)
        assert f.op == "lt"

    def test_less_than_or_equal_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="age", op="lte", value=65)
        assert f.op == "lte"

    def test_in_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="status", op="in", value=["active", "pending"])
        assert f.op == "in"
        assert f.value == ["active", "pending"]

    def test_like_filter(self) -> None:
        f: QueryFilter = QueryFilter(field="name", op="like", value="%Alice%")
        assert f.op == "like"

    def test_invalid_operator_raises_error(self) -> None:
        with pytest.raises(ValidationError):
            QueryFilter(field="x", op="invalid", value=1)  # type: ignore[arg-type]

    def test_field_is_required(self) -> None:
        with pytest.raises(ValidationError):
            QueryFilter(op="eq", value=1)  # type: ignore[call-arg]

    def test_value_can_be_none_for_eq(self) -> None:
        f: QueryFilter = QueryFilter(field="deleted_at", op="eq", value=None)
        assert f.value is None

    def test_value_can_be_boolean(self) -> None:
        f: QueryFilter = QueryFilter(field="is_active", op="eq", value=True)
        assert f.value is True


class TestSort:
    def test_ascending_sort(self) -> None:
        s: Sort = Sort(field="created_at", direction="asc")
        assert s.field == "created_at"
        assert s.direction == "asc"

    def test_descending_sort(self) -> None:
        s: Sort = Sort(field="created_at", direction="desc")
        assert s.direction == "desc"

    def test_invalid_direction_raises_error(self) -> None:
        with pytest.raises(ValidationError):
            Sort(field="x", direction="sideways")  # type: ignore[arg-type]

    def test_field_is_required(self) -> None:
        with pytest.raises(ValidationError):
            Sort(direction="asc")  # type: ignore[call-arg]


class TestPagination:
    def test_default_pagination(self) -> None:
        p: Pagination = Pagination()
        assert p.page == 1
        assert p.per_page == 20

    def test_custom_pagination(self) -> None:
        p: Pagination = Pagination(page=3, per_page=10)
        assert p.page == 3
        assert p.per_page == 10

    def test_page_must_be_at_least_1(self) -> None:
        with pytest.raises(ValidationError):
            Pagination(page=0)

    def test_per_page_must_be_at_least_1(self) -> None:
        with pytest.raises(ValidationError):
            Pagination(per_page=0)

    def test_per_page_capped_at_100(self) -> None:
        p: Pagination = Pagination(per_page=100)
        assert p.per_page == 100

    def test_per_page_exceeds_100_raises_error(self) -> None:
        with pytest.raises(ValidationError):
            Pagination(per_page=101)

    def test_offset_is_computed_correctly(self) -> None:
        p: Pagination = Pagination(page=3, per_page=10)
        assert p.offset == 20  # (3-1) * 10


class TestPaginatedResult:
    def test_computes_total_pages(self) -> None:
        result: PaginatedResult[int] = PaginatedResult(
            items=[1, 2, 3],
            total=25,
            page=1,
            per_page=10,
        )
        assert result.pages == 3

    def test_single_page_when_items_less_than_per_page(self) -> None:
        result: PaginatedResult[str] = PaginatedResult(
            items=["a"],
            total=1,
            page=1,
            per_page=20,
        )
        assert result.pages == 1

    def test_empty_result(self) -> None:
        result: PaginatedResult[int] = PaginatedResult(
            items=[],
            total=0,
            page=1,
            per_page=20,
        )
        assert result.items == []
        assert result.total == 0
        assert result.pages == 0

    def test_items_are_typed_correctly(self) -> None:
        result: PaginatedResult[str] = PaginatedResult(
            items=["hello", "world"],
            total=2,
            page=1,
            per_page=20,
        )
        first: str = result.items[0]
        assert first == "hello"

    def test_exact_page_boundary(self) -> None:
        result: PaginatedResult[int] = PaginatedResult(
            items=list(range(10)),
            total=20,
            page=1,
            per_page=10,
        )
        assert result.pages == 2

from __future__ import annotations

import asyncio
import os
from collections.abc import Generator
from uuid import uuid4

import pytest
from chassis_core.config import ChassisConfig
from chassis_core.exceptions import NotFoundError
from chassis_repo.base import BaseRepository
from chassis_repo.filters import PaginatedResult, Pagination, QueryFilter, Sort
from chassis_repo.session import get_session, setup_repo
from sqlalchemy import String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

TEST_DB: str = "test_base_repo.db"


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    status: Mapped[str] = mapped_column(String, default="active")


class UserRepo(BaseRepository[User]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)


@pytest.fixture(autouse=True)
def setup_db() -> Generator[None, None, None]:
    """Create fresh SQLite DB with schema before each test, drop after."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    config: ChassisConfig = ChassisConfig(database_url=f"sqlite+aiosqlite:///{TEST_DB}")
    setup_repo(config=config)

    async def create_tables() -> None:
        from sqlalchemy.ext.asyncio import create_async_engine

        engine = create_async_engine(f"sqlite+aiosqlite:///{TEST_DB}")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(create_tables())
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


@pytest.fixture
async def session() -> AsyncSession:
    async for s in get_session():
        return s
    msg: str = "unreachable"
    raise AssertionError(msg)


@pytest.fixture
def repo(session: AsyncSession) -> UserRepo:
    return UserRepo(session)


class TestGetById:
    async def test_returns_entity_when_exists(self, repo: UserRepo, session: AsyncSession) -> None:
        user: User = await repo.create({"name": "Alice", "email": "alice@test.com"})
        await session.commit()

        found: User | None = await repo.get_by_id(user.id)
        assert found is not None
        assert found.name == "Alice"

    async def test_returns_none_when_not_exists(self, repo: UserRepo) -> None:
        found: User | None = await repo.get_by_id("nonexistent-id")
        assert found is None


class TestList:
    async def _seed_users(self, repo: UserRepo, session: AsyncSession, count: int) -> None:
        for i in range(count):
            await repo.create({"name": f"User {i}", "email": f"user{i}@test.com"})
        await session.commit()

    async def test_default_pagination(self, repo: UserRepo, session: AsyncSession) -> None:
        await self._seed_users(repo, session, 25)
        result: PaginatedResult[User] = await repo.list()
        assert len(result.items) == 20
        assert result.total == 25
        assert result.page == 1
        assert result.pages == 2

    async def test_custom_pagination(self, repo: UserRepo, session: AsyncSession) -> None:
        await self._seed_users(repo, session, 25)
        result: PaginatedResult[User] = await repo.list(pagination=Pagination(page=2, per_page=10))
        assert len(result.items) == 10
        assert result.page == 2

    async def test_filter_by_field(self, repo: UserRepo, session: AsyncSession) -> None:
        await self._seed_users(repo, session, 5)
        result: PaginatedResult[User] = await repo.list(
            filters=[QueryFilter(field="name", op="eq", value="User 1")]
        )
        assert result.total == 1
        assert result.items[0].name == "User 1"

    async def test_sort_descending(self, repo: UserRepo, session: AsyncSession) -> None:
        await self._seed_users(repo, session, 5)
        result: PaginatedResult[User] = await repo.list(sort=[Sort(field="name", direction="desc")])
        names: list[str] = [u.name for u in result.items]
        assert names == sorted(names, reverse=True)

    async def test_empty_list_when_no_entities(self, repo: UserRepo) -> None:
        result: PaginatedResult[User] = await repo.list()
        assert result.items == []
        assert result.total == 0

    async def test_multiple_filters(self, repo: UserRepo, session: AsyncSession) -> None:
        await repo.create({"name": "Alice", "email": "a@test.com", "status": "active"})
        await repo.create({"name": "Bob", "email": "b@test.com", "status": "inactive"})
        await session.commit()

        result: PaginatedResult[User] = await repo.list(
            filters=[
                QueryFilter(field="status", op="eq", value="active"),
                QueryFilter(field="name", op="eq", value="Alice"),
            ]
        )
        assert result.total == 1
        assert result.items[0].name == "Alice"


class TestCreate:
    async def test_creates_entity_with_given_data(
        self, repo: UserRepo, session: AsyncSession
    ) -> None:
        user: User = await repo.create({"name": "Alice", "email": "alice@test.com"})
        await session.commit()

        assert user.id is not None
        assert user.name == "Alice"
        assert user.email == "alice@test.com"
        assert user.status == "active"  # default

    async def test_entity_is_persisted(self, repo: UserRepo, session: AsyncSession) -> None:
        user: User = await repo.create({"name": "Bob", "email": "bob@test.com"})
        await session.commit()

        found: User | None = await repo.get_by_id(user.id)
        assert found is not None
        assert found.name == "Bob"


class TestUpdate:
    async def test_updates_existing_entity(self, repo: UserRepo, session: AsyncSession) -> None:
        user: User = await repo.create({"name": "Old", "email": "old@test.com"})
        await session.commit()

        updated: User = await repo.update(user.id, {"name": "New"})
        await session.commit()

        assert updated.name == "New"
        assert updated.email == "old@test.com"  # unchanged

    async def test_raises_not_found_for_nonexistent(self, repo: UserRepo) -> None:
        with pytest.raises(NotFoundError):
            await repo.update("nonexistent", {"name": "New"})


class TestDelete:
    async def test_deletes_existing_entity(self, repo: UserRepo, session: AsyncSession) -> None:
        user: User = await repo.create({"name": "DeleteMe", "email": "del@test.com"})
        await session.commit()

        deleted: bool = await repo.delete(user.id)
        await session.commit()

        assert deleted is True
        found: User | None = await repo.get_by_id(user.id)
        assert found is None

    async def test_returns_false_for_nonexistent(self, repo: UserRepo) -> None:
        deleted: bool = await repo.delete("nonexistent")
        assert deleted is False

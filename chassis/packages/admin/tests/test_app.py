from __future__ import annotations

import asyncio
import os
from collections.abc import Generator
from uuid import uuid4

import pytest
from chassis_admin.app import AdminAuthConfig, create_admin_app
from chassis_core.config import ChassisConfig
from chassis_repo.session import get_session, setup_repo
from sqlalchemy import String
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from starlette.testclient import TestClient

TEST_DB: str = "test_admin.db"


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)


def _get_session_cookie(client: TestClient) -> str:
    resp: object = client.post(
        "/login",
        data={"username": "admin", "password": "secret"},
        follow_redirects=False,
    )
    return resp.cookies["session"]  # type: ignore[union-attr]


@pytest.fixture(autouse=True)
def setup_db() -> Generator[None, None, None]:
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    config: ChassisConfig = ChassisConfig(database_url=f"sqlite+aiosqlite:///{TEST_DB}")
    setup_repo(config=config)

    async def create_tables() -> None:
        engine = create_async_engine(f"sqlite+aiosqlite:///{TEST_DB}")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(create_tables())
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


@pytest.fixture
def client() -> TestClient:
    auth: AdminAuthConfig = AdminAuthConfig(username="admin", password="secret")
    admin_app = create_admin_app(
        models={"users": User},
        auth=auth,
    )
    return TestClient(admin_app, raise_server_exceptions=False)


class TestDashboard:
    def test_dashboard_shows_registered_models(self, client: TestClient) -> None:
        session: str = _get_session_cookie(client)
        response: object = client.get("/", cookies={"session": session})
        assert response.status_code == 200  # type: ignore[union-attr]
        html: str = response.text  # type: ignore[union-attr]
        assert "users" in html.lower()


class TestTableViewer:
    async def _seed_users(self, count: int) -> None:
        async for session in get_session():
            for i in range(count):
                user = User(name=f"User {i}", email=f"user{i}@test.com")
                session.add(user)
            await session.commit()

    def test_table_view_shows_paginated_data(self, client: TestClient) -> None:
        asyncio.run(self._seed_users(5))
        session: str = _get_session_cookie(client)
        response: object = client.get("/users/", cookies={"session": session})
        assert response.status_code == 200  # type: ignore[union-attr]
        html: str = response.text  # type: ignore[union-attr]
        # Should show at least one user
        assert "User 0" in html

    def test_record_detail_shows_columns(self, client: TestClient) -> None:
        asyncio.run(self._seed_users(1))
        session: str = _get_session_cookie(client)

        # First, get the user ID from the table view
        list_resp: object = client.get("/users/", cookies={"session": session})
        html: str = list_resp.text  # type: ignore[union-attr]

        # Extract the first user ID from the HTML
        # The detail link contains /users/<id>/
        import re

        match = re.search(r'/users/([^/"]+)/', html)
        assert match is not None, f"Could not find user ID in HTML: {html[:500]}"
        user_id: str = match.group(1)

        # Now visit the detail page
        detail_resp: object = client.get(f"/users/{user_id}/", cookies={"session": session})
        assert detail_resp.status_code == 200  # type: ignore[union-attr]
        detail_html: str = detail_resp.text  # type: ignore[union-attr]
        assert user_id in detail_html

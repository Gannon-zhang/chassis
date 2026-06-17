from __future__ import annotations

import asyncio
import os
from collections.abc import Generator
from typing import get_args

import pytest
from chassis_core.config import ChassisConfig
from chassis_repo.session import SessionDep, get_session, setup_repo
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

TEST_DB_PATH: str = "test_repo.db"


@pytest.fixture(autouse=True)
def clean_db() -> Generator[None, None, None]:
    """Remove test DB before each test to ensure clean state."""
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    yield
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest.fixture
def db_config() -> ChassisConfig:
    return ChassisConfig(database_url="sqlite+aiosqlite:///test_repo.db")


class TestGetSession:
    def test_yields_async_session(self, db_config: ChassisConfig) -> None:
        setup_repo(config=db_config)

        async def call() -> bool:
            async for session in get_session():
                result = await session.execute(text("SELECT 1"))
                return result.scalar() == 1  # type: ignore[no-any-return]
            return False

        assert asyncio.run(call()) is True

    def test_session_is_cleaned_up_after_yield(self, db_config: ChassisConfig) -> None:
        """Verify get_session completes without errors — cleanup runs in finally."""
        setup_repo(config=db_config)

        async def call() -> None:
            async for session in get_session():
                result = await session.execute(text("SELECT 1"))
                assert result.scalar() == 1  # type: ignore[comparison-overlap]

        # Should complete without errors — commit + close ran in finally
        asyncio.run(call())

    def test_multiple_sessions_are_independent(self, db_config: ChassisConfig) -> None:
        setup_repo(config=db_config)

        async def call() -> list[int]:
            ids: list[int] = []
            async for s1 in get_session():
                ids.append(id(s1))
            async for s2 in get_session():
                ids.append(id(s2))
            return ids

        ids: list[int] = asyncio.run(call())
        assert ids[0] != ids[1]  # Different session objects


class TestSetupRepo:
    def test_setup_repo_with_sqlite_url(self) -> None:
        config: ChassisConfig = ChassisConfig(database_url="sqlite+aiosqlite:///test_setup.db")
        setup_repo(config=config)

        async def call() -> bool:
            async for session in get_session():
                result = await session.execute(text("SELECT 1"))
                return result.scalar() == 1  # type: ignore[no-any-return]
            return False

        assert asyncio.run(call()) is True


class TestSessionDepIntegration:
    @pytest.fixture
    def app(self, db_config: ChassisConfig) -> FastAPI:
        setup_repo(config=db_config)
        app: FastAPI = FastAPI()

        @app.get("/db-test")
        async def db_test(session: SessionDep) -> dict[str, str]:  # type: ignore[valid-type]
            result = await session.execute(text("SELECT 1"))
            val: int = result.scalar()  # type: ignore[assignment]
            return {"value": str(val)}

        @app.post("/db-create")
        async def db_create(session: SessionDep) -> dict[str, str]:  # type: ignore[valid-type]
            create_sql: str = "CREATE TABLE IF NOT EXISTS test_table (id INTEGER PRIMARY KEY)"
            await session.execute(text(create_sql))
            await session.execute(text("INSERT INTO test_table VALUES (42)"))
            return {"status": "created"}

        @app.get("/db-check")
        async def db_check(session: SessionDep) -> dict[str, str]:  # type: ignore[valid-type]
            result = await session.execute(text("SELECT id FROM test_table"))
            row = result.fetchone()
            return {"id": str(row[0]) if row else "none"}

        @app.post("/db-fail")
        async def db_fail(session: SessionDep) -> dict[str, str]:  # type: ignore[valid-type]
            await session.execute(text("INSERT INTO test_table VALUES (1)"))
            msg: str = "intentional failure"
            raise ValueError(msg)

        return app

    @pytest.fixture
    def client(self, app: FastAPI) -> TestClient:
        return TestClient(app, raise_server_exceptions=False)

    def test_fastapi_route_gets_session(self, client: TestClient) -> None:
        response: object = client.get("/db-test")
        assert response.status_code == 200  # type: ignore[union-attr]
        assert response.json() == {"value": "1"}  # type: ignore[union-attr]

    def test_create_and_read_in_separate_requests(self, client: TestClient) -> None:
        # Create table and insert
        create_resp: object = client.post("/db-create")
        assert create_resp.status_code == 200  # type: ignore[union-attr]
        # Read in separate request (separate session)
        check_resp: object = client.get("/db-check")
        assert check_resp.status_code == 200  # type: ignore[union-attr]
        assert check_resp.json() == {"id": "42"}  # type: ignore[union-attr]

    def test_failed_request_rolls_back(self, client: TestClient) -> None:
        # First, create the table
        client.post("/db-create")
        # Then try to insert + fail
        client.post("/db-fail")
        # The INSERT should have been rolled back
        check_resp: object = client.get("/db-check")
        data: dict[str, str] = check_resp.json()  # type: ignore[union-attr]
        # Only the original 42 should exist, not the failed 1
        assert data["id"] == "42"


class TestSessionDepTypeAnnotation:
    def test_session_dep_is_annotated_type(self) -> None:
        args: tuple[object, ...] = get_args(SessionDep)
        assert len(args) == 2
        assert args[0] is AsyncSession
        assert args[1] is not None

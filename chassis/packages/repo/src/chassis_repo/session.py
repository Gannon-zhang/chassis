from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from chassis_core.config import ChassisConfig
from chassis_core.exceptions import ChassisException
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

_session_factory: async_sessionmaker[AsyncSession] | None = None


def setup_repo(
    *,
    config: ChassisConfig | None = None,
) -> None:
    """Configure the SQLAlchemy async engine and session factory.

    Reads database_url from ChassisConfig. Creates an async engine with
    connection pooling and a session factory. For SQLite, uses StaticPool
    (single connection) to avoid concurrent write issues.

    Args:
        app: Optional FastAPI app to store config in app.state.
        config: ChassisConfig with database_url. If None, reads from env.
    """
    global _session_factory

    if config is None:
        config = ChassisConfig()

    if config.database_url.startswith("sqlite"):
        from sqlalchemy.pool import StaticPool

        engine = create_async_engine(
            config.database_url,
            echo=config.debug,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    else:
        engine = create_async_engine(
            config.database_url,
            echo=config.debug,
        )

    _session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Async generator that yields a session and closes it after the request.

    Usage:
        @app.get("/items")
        async def list_items(session: SessionDep) -> list[Item]:
            ...
    """
    if _session_factory is None:
        raise ChassisException(
            code="REPO_NOT_CONFIGURED",
            message="Database not configured. Call setup_repo() before using SessionDep.",
        )

    async with _session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


SessionDep: Annotated[AsyncSession, Depends(get_session)] = Annotated[
    AsyncSession, Depends(get_session)
]
"""FastAPI dependency that injects an AsyncSession.

Usage:
    @app.get("/items")
    async def list_items(session: SessionDep) -> list[Item]:
        result = await session.execute(select(Item))
        return list(result.scalars().all())
"""

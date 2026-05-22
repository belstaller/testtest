"""
Database connection — src/infrastructure/database/connection.py

Creates the SQLAlchemy async engine and session factory.
All configuration is read from environment variables here —
never from domain or application layers.

LAYER: infrastructure — may use third-party libs and process.env.
"""

from __future__ import annotations

import os

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool


def _get_database_url() -> str:
    url = os.environ.get("ASYNC_DATABASE_URL") or os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "Neither ASYNC_DATABASE_URL nor DATABASE_URL environment variable is set."
        )
    # Ensure the async driver prefix is used for SQLAlchemy async engine.
    if url.startswith("postgresql://") or url.startswith("postgresql+psycopg2://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        url = url.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)
    return url


def create_engine(*, echo: bool = False) -> AsyncEngine:
    """Create and return an async SQLAlchemy engine."""
    database_url = _get_database_url()
    return create_async_engine(
        database_url,
        echo=echo,
        pool_pre_ping=True,
        # NullPool is safer for serverless / short-lived processes.
        # Switch to AsyncAdaptedQueuePool for long-running servers.
        poolclass=NullPool,
    )


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Create and return a session factory bound to the given engine."""
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


# Module-level singletons — initialised lazily via get_engine() / get_session_factory().
_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Return the module-level engine, creating it on first call."""
    global _engine
    if _engine is None:
        _engine = create_engine(echo=os.environ.get("APP_ENV") == "development")
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the module-level session factory, creating it on first call."""
    global _session_factory
    if _session_factory is None:
        _session_factory = create_session_factory(get_engine())
    return _session_factory


async def get_db_session() -> AsyncSession:  # type: ignore[return]
    """
    FastAPI dependency that yields a database session per request.

    Usage in a route:
        async def route(db: AsyncSession = Depends(get_db_session)):
            ...
    """
    factory = get_session_factory()
    async with factory() as session:
        yield session

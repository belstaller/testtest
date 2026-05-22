"""
Integration tests for the /api/users endpoints.

Requires:
  - A running PostgreSQL instance
  - TEST_DATABASE_URL environment variable set

Run:
    pytest tests/integration -v -m integration
"""

from __future__ import annotations

import os

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.infrastructure.database.base import Base
from src.infrastructure.database.connection import get_db_session
from src.interfaces.api.main import create_app

pytestmark = pytest.mark.integration

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/anthropic_test_test",
)


@pytest_asyncio.fixture(scope="module")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def session(test_engine):
    factory = async_sessionmaker(
        test_engine, expire_on_commit=False, autoflush=False
    )
    async with factory() as s:
        yield s
        await s.rollback()


@pytest_asyncio.fixture
async def client(session: AsyncSession):
    app = create_app()
    app.dependency_overrides[get_db_session] = lambda: session
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


class TestHealthEndpoint:
    async def test_health_returns_200(self, client: AsyncClient) -> None:
        res = await client.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"


class TestCreateUserEndpoint:
    async def test_creates_user(self, client: AsyncClient) -> None:
        res = await client.post(
            "/api/users/",
            json={"email": "test@example.com", "full_name": "Test User", "role": "member"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["role"] == "member"
        assert data["is_active"] is True

    async def test_returns_422_on_duplicate_email(self, client: AsyncClient) -> None:
        payload = {"email": "dup@example.com", "full_name": "Dup User"}
        await client.post("/api/users/", json=payload)
        res = await client.post("/api/users/", json=payload)
        assert res.status_code == 422

    async def test_returns_422_on_invalid_email(self, client: AsyncClient) -> None:
        res = await client.post(
            "/api/users/",
            json={"email": "not-an-email", "full_name": "Bad User"},
        )
        assert res.status_code == 422

"""
Unit tests for the CreateUserUseCase.

Uses an in-memory fake repository — no database required.
"""

from __future__ import annotations

from typing import Optional

import pytest

from src.application.dtos.user_dtos import CreateUserInputDTO
from src.application.use_cases.create_user import CreateUserUseCase
from src.domain.entities.user import User
from src.domain.exceptions import DomainValidationError
from src.domain.repositories.user_repository import IUserRepository


class FakeUserRepository(IUserRepository):
    """In-memory repository for testing."""

    def __init__(self) -> None:
        self._store: dict[str, User] = {}

    async def save(self, user: User) -> User:
        self._store[user.id] = user
        return user

    async def find_by_id(self, user_id: str) -> Optional[User]:
        return self._store.get(user_id)

    async def find_by_email(self, email: str) -> Optional[User]:
        for user in self._store.values():
            if str(user.email) == email.strip().lower():
                return user
        return None

    async def find_all(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        active_only: bool = False,
    ) -> list[User]:
        users = list(self._store.values())
        if active_only:
            users = [u for u in users if u.is_active]
        return users[offset : offset + limit]

    async def delete(self, user_id: str) -> bool:
        if user_id in self._store:
            del self._store[user_id]
            return True
        return False

    async def count(self, *, active_only: bool = False) -> int:
        if active_only:
            return sum(1 for u in self._store.values() if u.is_active)
        return len(self._store)


@pytest.fixture
def repo() -> FakeUserRepository:
    return FakeUserRepository()


@pytest.fixture
def use_case(repo: FakeUserRepository) -> CreateUserUseCase:
    return CreateUserUseCase(user_repository=repo)


class TestCreateUserUseCase:
    async def test_creates_user_successfully(
        self, use_case: CreateUserUseCase
    ) -> None:
        dto = CreateUserInputDTO(
            email="alice@example.com",
            full_name="Alice Smith",
            role="member",
        )
        result = await use_case.execute(dto)

        assert result.email == "alice@example.com"
        assert result.full_name == "Alice Smith"
        assert result.role == "member"
        assert result.is_active is True
        assert result.id is not None

    async def test_raises_when_email_already_exists(
        self, use_case: CreateUserUseCase
    ) -> None:
        dto = CreateUserInputDTO(
            email="alice@example.com", full_name="Alice"
        )
        await use_case.execute(dto)

        with pytest.raises(DomainValidationError, match="already exists"):
            await use_case.execute(dto)

    async def test_raises_on_invalid_email(
        self, use_case: CreateUserUseCase
    ) -> None:
        dto = CreateUserInputDTO(email="not-valid", full_name="Alice")
        with pytest.raises(ValueError):
            await use_case.execute(dto)

    async def test_returns_dto_not_entity(
        self, use_case: CreateUserUseCase
    ) -> None:
        """Use case must return a DTO, not a domain entity."""
        from src.application.dtos.user_dtos import UserOutputDTO

        dto = CreateUserInputDTO(email="alice@example.com", full_name="Alice")
        result = await use_case.execute(dto)
        assert isinstance(result, UserOutputDTO)

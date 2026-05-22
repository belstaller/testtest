"""
SQLAlchemyUserRepository — src/infrastructure/repositories/sqlalchemy_user_repository.py

Concrete implementation of IUserRepository using SQLAlchemy async ORM.

Responsibilities:
  - Execute SQL via SQLAlchemy
  - Map UserModel (ORM row) ↔ User (domain entity)
  - Catch infrastructure errors and re-raise as domain exceptions

LAYER: infrastructure — implements a domain interface; no business logic.
"""

from __future__ import annotations

from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.user import User
from src.domain.repositories.user_repository import IUserRepository
from src.domain.value_objects.email import Email
from src.domain.value_objects.user_role import UserRole
from src.domain.exceptions import EntityNotFoundError

from src.infrastructure.database.models import UserModel


class SQLAlchemyUserRepository(IUserRepository):
    """
    PostgreSQL-backed User repository.

    Injected with an AsyncSession per request so that it participates
    in the caller's transaction boundary.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ------------------------------------------------------------------ #
    #  IUserRepository implementation                                      #
    # ------------------------------------------------------------------ #

    async def save(self, user: User) -> User:
        """Insert or update a user row, then return the refreshed entity."""
        existing = await self._session.get(UserModel, user.id)

        if existing is None:
            # INSERT
            model = self._to_model(user)
            self._session.add(model)
        else:
            # UPDATE — map domain fields onto the existing ORM row
            existing.email = str(user.email)
            existing.full_name = user.full_name
            existing.role = user.role.value
            existing.is_active = user.is_active
            existing.updated_at = user.updated_at
            model = existing

        await self._session.flush()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def find_by_id(self, user_id: str) -> Optional[User]:
        model = await self._session.get(UserModel, user_id)
        if model is None:
            return None
        return self._to_entity(model)

    async def find_by_email(self, email: str) -> Optional[User]:
        stmt = select(UserModel).where(
            UserModel.email == email.strip().lower()
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return self._to_entity(model)

    async def find_all(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        active_only: bool = False,
    ) -> list[User]:
        stmt = select(UserModel).order_by(UserModel.created_at.desc())
        if active_only:
            stmt = stmt.where(UserModel.is_active.is_(True))
        stmt = stmt.limit(limit).offset(offset)

        result = await self._session.execute(stmt)
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def delete(self, user_id: str) -> bool:
        model = await self._session.get(UserModel, user_id)
        if model is None:
            return False
        await self._session.delete(model)
        await self._session.flush()
        return True

    async def count(self, *, active_only: bool = False) -> int:
        stmt = select(func.count()).select_from(UserModel)
        if active_only:
            stmt = stmt.where(UserModel.is_active.is_(True))
        result = await self._session.execute(stmt)
        return result.scalar_one()

    # ------------------------------------------------------------------ #
    #  Private mapping helpers                                             #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _to_model(user: User) -> UserModel:
        """Convert a domain User entity to a SQLAlchemy UserModel."""
        return UserModel(
            id=user.id,
            email=str(user.email),
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        """
        Convert a SQLAlchemy UserModel row to a domain User entity.

        Note: We bypass User.create() here because the entity already
        exists in the DB (invariants were enforced on creation).
        We use direct construction to avoid re-generating a new UUID.
        """
        return User(
            id=model.id,
            email=Email(model.email),
            full_name=model.full_name,
            role=UserRole(model.role),
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

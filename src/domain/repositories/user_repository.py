"""
IUserRepository — src/domain/repositories/user_repository.py

Defines the abstract contract for persisting and retrieving User entities.
Implementations live in src/infrastructure/.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.domain.entities.user import User


class IUserRepository(ABC):
    """
    Repository interface for the User aggregate.

    All methods are async so that any implementation (SQL, in-memory,
    external API) can use async I/O without changing the interface.
    """

    @abstractmethod
    async def save(self, user: User) -> User:
        """
        Persist a new User or update an existing one.

        Returns the saved User (may include DB-generated fields).
        """
        ...

    @abstractmethod
    async def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the User with the given id, or None if not found."""
        ...

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Return the User with the given email, or None if not found."""
        ...

    @abstractmethod
    async def find_all(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        active_only: bool = False,
    ) -> list[User]:
        """
        Return a paginated list of users.

        Args:
            limit:       Maximum number of users to return.
            offset:      Number of users to skip (for pagination).
            active_only: When True, only return active users.
        """
        ...

    @abstractmethod
    async def delete(self, user_id: str) -> bool:
        """
        Hard-delete a user by id.

        Returns True if the user was found and deleted, False otherwise.
        For soft-deletes, use User.deactivate() + save() instead.
        """
        ...

    @abstractmethod
    async def count(self, *, active_only: bool = False) -> int:
        """Return the total number of users (optionally only active ones)."""
        ...

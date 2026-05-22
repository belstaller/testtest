"""
IUnitOfWork port — src/application/ports/unit_of_work.py

The Unit of Work pattern groups repository operations into a single
atomic transaction.  This port defines the contract; the implementation
lives in infrastructure/.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Optional, Type

from src.domain.repositories.user_repository import IUserRepository


class IUnitOfWork(ABC):
    """
    Abstract Unit of Work.

    Usage (in a use case):

        async with uow:
            user = User.create(...)
            await uow.users.save(user)
            await uow.commit()
    """

    users: IUserRepository

    @abstractmethod
    async def commit(self) -> None:
        """Commit the current transaction."""
        ...

    @abstractmethod
    async def rollback(self) -> None:
        """Roll back the current transaction."""
        ...

    async def __aenter__(self) -> "IUnitOfWork":
        return self

    async def __aexit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()

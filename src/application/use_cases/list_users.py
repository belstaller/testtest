"""
ListUsersUseCase — src/application/use_cases/list_users.py

Returns a paginated list of users.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.repositories.user_repository import IUserRepository

from src.application.dtos.user_dtos import (
    ListUsersInputDTO,
    UserListOutputDTO,
)
from src.application.mappers.user_mapper import UserMapper


class ListUsersUseCase:
    """Use case: list users with optional pagination and filtering."""

    def __init__(self, user_repository: IUserRepository) -> None:
        self._repo = user_repository

    async def execute(self, dto: ListUsersInputDTO) -> UserListOutputDTO:
        """
        Execute the list-users use case.

        Args:
            dto: Pagination + filter parameters.

        Returns:
            UserListOutputDTO containing items and total count.
        """
        users = await self._repo.find_all(
            limit=dto.limit,
            offset=dto.offset,
            active_only=dto.active_only,
        )
        total = await self._repo.count(active_only=dto.active_only)

        return UserListOutputDTO(
            items=UserMapper.to_output_dto_list(users),
            total=total,
            limit=dto.limit,
            offset=dto.offset,
        )

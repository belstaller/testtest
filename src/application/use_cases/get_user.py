"""
GetUserUseCase — src/application/use_cases/get_user.py

Fetches a single user by their unique id.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.repositories.user_repository import IUserRepository
from src.domain.exceptions import EntityNotFoundError

from src.application.dtos.user_dtos import GetUserInputDTO, UserOutputDTO
from src.application.mappers.user_mapper import UserMapper


class GetUserUseCase:
    """Use case: retrieve a user by ID."""

    def __init__(self, user_repository: IUserRepository) -> None:
        self._repo = user_repository

    async def execute(self, dto: GetUserInputDTO) -> UserOutputDTO:
        """
        Execute the get-user use case.

        Args:
            dto: Contains the user_id to look up.

        Returns:
            UserOutputDTO for the found user.

        Raises:
            EntityNotFoundError: If no user exists with the given id.
        """
        user = await self._repo.find_by_id(dto.user_id)
        if user is None:
            raise EntityNotFoundError("User", dto.user_id)
        return UserMapper.to_output_dto(user)

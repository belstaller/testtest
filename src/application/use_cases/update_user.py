"""
UpdateUserUseCase — src/application/use_cases/update_user.py

Updates mutable fields on an existing User (full_name, role).

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.repositories.user_repository import IUserRepository
from src.domain.exceptions import EntityNotFoundError

from src.application.dtos.user_dtos import UpdateUserInputDTO, UserOutputDTO
from src.application.mappers.user_mapper import UserMapper


class UpdateUserUseCase:
    """Use case: update a user's mutable fields."""

    def __init__(self, user_repository: IUserRepository) -> None:
        self._repo = user_repository

    async def execute(self, dto: UpdateUserInputDTO) -> UserOutputDTO:
        """
        Execute the update-user use case.

        Only fields present in the DTO (i.e. not None) are updated.

        Args:
            dto: Contains user_id and optional updated fields.

        Returns:
            UserOutputDTO representing the updated user.

        Raises:
            EntityNotFoundError: If no user exists with the given id.
            DomainValidationError: If a domain invariant is violated.
        """
        user = await self._repo.find_by_id(dto.user_id)
        if user is None:
            raise EntityNotFoundError("User", dto.user_id)

        if dto.full_name is not None:
            user.update_full_name(dto.full_name)

        if dto.role is not None:
            user.change_role(dto.role)

        saved_user = await self._repo.save(user)
        return UserMapper.to_output_dto(saved_user)

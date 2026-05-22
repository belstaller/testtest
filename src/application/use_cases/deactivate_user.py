"""
DeactivateUserUseCase — src/application/use_cases/deactivate_user.py

Soft-deletes a user by marking them inactive.
Enforces the domain rule that only the user themselves or an admin
can perform this action.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.repositories.user_repository import IUserRepository
from src.domain.services.user_domain_service import UserDomainService
from src.domain.exceptions import EntityNotFoundError

from src.application.dtos.user_dtos import DeactivateUserInputDTO, UserOutputDTO
from src.application.mappers.user_mapper import UserMapper


class DeactivateUserUseCase:
    """Use case: deactivate (soft-delete) a user account."""

    def __init__(self, user_repository: IUserRepository) -> None:
        self._repo = user_repository
        self._domain_service = UserDomainService()

    async def execute(self, dto: DeactivateUserInputDTO) -> UserOutputDTO:
        """
        Execute the deactivate-user use case.

        Args:
            dto: Contains the ID of the requesting user and the target user.

        Returns:
            UserOutputDTO representing the now-inactive user.

        Raises:
            EntityNotFoundError: If either user doesn't exist.
            DomainValidationError: If the requesting user lacks permission.
        """
        requesting_user = await self._repo.find_by_id(dto.requesting_user_id)
        if requesting_user is None:
            raise EntityNotFoundError("User", dto.requesting_user_id)

        target_user = await self._repo.find_by_id(dto.target_user_id)
        if target_user is None:
            raise EntityNotFoundError("User", dto.target_user_id)

        # Domain service enforces the permission rule.
        UserDomainService.assert_can_deactivate(requesting_user, target_user)

        # Domain entity method enforces the state transition invariant.
        target_user.deactivate()

        saved_user = await self._repo.save(target_user)
        return UserMapper.to_output_dto(saved_user)

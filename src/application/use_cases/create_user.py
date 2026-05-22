"""
CreateUserUseCase — src/application/use_cases/create_user.py

Orchestrates the creation of a new User.

Steps:
  1. Check that the email is not already registered.
  2. Create a new User entity (all invariants enforced in domain).
  3. Persist via the repository interface.
  4. Return a UserOutputDTO (never a raw domain entity).

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.entities.user import User
from src.domain.repositories.user_repository import IUserRepository
from src.domain.services.user_domain_service import UserDomainService
from src.domain.exceptions import DomainValidationError

from src.application.dtos.user_dtos import CreateUserInputDTO, UserOutputDTO
from src.application.mappers.user_mapper import UserMapper


class CreateUserUseCase:
    """
    Use case: register a new user in the system.

    Dependencies are injected via the constructor so that this class
    remains independent of any concrete infrastructure.
    """

    def __init__(self, user_repository: IUserRepository) -> None:
        self._repo = user_repository

    async def execute(self, dto: CreateUserInputDTO) -> UserOutputDTO:
        """
        Execute the create-user use case.

        Args:
            dto: Validated input data (email, full_name, role).

        Returns:
            UserOutputDTO representing the newly created user.

        Raises:
            DomainValidationError: If any domain invariant is violated,
                                   including email already taken.
        """
        # 1. Ensure the email is not already registered.
        #    We fetch by email rather than loading all users for efficiency.
        existing = await self._repo.find_by_email(dto.email)
        if existing is not None:
            raise DomainValidationError(
                f"A user with email {dto.email!r} already exists."
            )

        # 2. Create the domain entity (enforces all invariants).
        new_user = User.create(
            email=dto.email,
            full_name=dto.full_name,
            role=dto.role,
        )

        # 3. Persist through the repository interface.
        saved_user = await self._repo.save(new_user)

        # 4. Return a DTO — never a raw entity.
        return UserMapper.to_output_dto(saved_user)

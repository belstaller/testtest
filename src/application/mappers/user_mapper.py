"""
UserMapper — src/application/mappers/user_mapper.py

Responsible for converting between domain entities and DTOs.
No business logic here — pure structural transformation.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from src.domain.entities.user import User
from src.application.dtos.user_dtos import UserOutputDTO


class UserMapper:
    """Transforms User entities into output DTOs."""

    @staticmethod
    def to_output_dto(user: User) -> UserOutputDTO:
        """Convert a domain User entity to a UserOutputDTO."""
        return UserOutputDTO(
            id=user.id,
            email=str(user.email),
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    @staticmethod
    def to_output_dto_list(users: list[User]) -> list[UserOutputDTO]:
        """Convert a list of domain User entities to a list of UserOutputDTOs."""
        return [UserMapper.to_output_dto(u) for u in users]

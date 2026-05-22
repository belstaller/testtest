"""
User entity — src/domain/entities/user.py

An Entity has a unique identity (id) and a lifecycle.
All invariants are enforced inside the constructor so that
a User object can never exist in an invalid state.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.domain.value_objects.email import Email
from src.domain.value_objects.user_role import UserRole
from src.domain.exceptions import DomainValidationError


@dataclass
class User:
    """
    Core User entity.

    Identity is carried by `id` (UUID).  Two User instances with the
    same `id` are considered equal regardless of other field values.
    """

    id: str
    email: Email
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    updated_at: datetime

    # ------------------------------------------------------------------ #
    #  Factory / constructor                                               #
    # ------------------------------------------------------------------ #

    @classmethod
    def create(
        cls,
        email: str,
        full_name: str,
        role: str = UserRole.MEMBER.value,
    ) -> "User":
        """
        Factory method — validates inputs and returns a new User.
        Raises DomainValidationError if any invariant is violated.
        """
        validated_email = Email(email)
        validated_role = UserRole.from_str(role)

        full_name = full_name.strip()
        if not full_name:
            raise DomainValidationError("full_name must not be empty.")
        if len(full_name) > 120:
            raise DomainValidationError(
                "full_name must be 120 characters or fewer."
            )

        now = datetime.now(tz=timezone.utc)
        return cls(
            id=str(uuid.uuid4()),
            email=validated_email,
            full_name=full_name,
            role=validated_role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )

    # ------------------------------------------------------------------ #
    #  Domain behaviour                                                    #
    # ------------------------------------------------------------------ #

    def deactivate(self) -> None:
        """Mark the user as inactive (soft-delete)."""
        if not self.is_active:
            raise DomainValidationError("User is already inactive.")
        self.is_active = False
        self.updated_at = datetime.now(tz=timezone.utc)

    def activate(self) -> None:
        """Re-activate a previously deactivated user."""
        if self.is_active:
            raise DomainValidationError("User is already active.")
        self.is_active = True
        self.updated_at = datetime.now(tz=timezone.utc)

    def change_role(self, new_role: str) -> None:
        """Change the user's role."""
        self.role = UserRole.from_str(new_role)
        self.updated_at = datetime.now(tz=timezone.utc)

    def update_full_name(self, full_name: str) -> None:
        """Update the user's display name."""
        full_name = full_name.strip()
        if not full_name:
            raise DomainValidationError("full_name must not be empty.")
        if len(full_name) > 120:
            raise DomainValidationError(
                "full_name must be 120 characters or fewer."
            )
        self.full_name = full_name
        self.updated_at = datetime.now(tz=timezone.utc)

    # ------------------------------------------------------------------ #
    #  Equality — identity-based                                           #
    # ------------------------------------------------------------------ #

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, User):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return (
            f"User(id={self.id!r}, email={self.email!r}, "
            f"role={self.role!r}, is_active={self.is_active!r})"
        )

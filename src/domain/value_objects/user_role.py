"""
UserRole value object — src/domain/value_objects/user_role.py

Represents the role of a user in the system as a safe enum-backed
value object. Using an explicit class (rather than a bare str) keeps
role comparisons type-safe inside the domain.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

from enum import Enum

from src.domain.exceptions import DomainValidationError


class UserRole(str, Enum):
    """
    Allowed roles for a User entity.

    Inheriting from `str` means instances serialise to their value
    automatically (e.g. in JSON responses) without extra mapping.
    """

    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"

    # ------------------------------------------------------------------ #
    #  Factory                                                             #
    # ------------------------------------------------------------------ #

    @classmethod
    def from_str(cls, value: str) -> "UserRole":
        """
        Parse a string into a UserRole.

        Raises DomainValidationError for unrecognised values so that
        callers never need to catch a raw KeyError/ValueError.
        """
        try:
            return cls(value.strip().lower())
        except ValueError:
            allowed = ", ".join(r.value for r in cls)
            raise DomainValidationError(
                f"Invalid role {value!r}. Allowed values: {allowed}."
            )

    # ------------------------------------------------------------------ #
    #  Convenience                                                         #
    # ------------------------------------------------------------------ #

    def is_admin(self) -> bool:
        return self == UserRole.ADMIN

    def can_write(self) -> bool:
        """Admins and members can write; viewers are read-only."""
        return self in (UserRole.ADMIN, UserRole.MEMBER)

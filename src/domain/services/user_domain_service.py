"""
UserDomainService — src/domain/services/user_domain_service.py

Domain services hold business logic that doesn't naturally belong to a
single entity.  This service encapsulates rules about user uniqueness
and privilege escalation that span the User aggregate.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

from src.domain.entities.user import User
from src.domain.value_objects.user_role import UserRole
from src.domain.exceptions import DomainValidationError


class UserDomainService:
    """
    Stateless domain service for cross-entity User rules.

    Receives its dependencies as constructor arguments (no I/O here —
    that belongs in application or infrastructure).
    """

    # ------------------------------------------------------------------ #
    #  Business rules                                                      #
    # ------------------------------------------------------------------ #

    @staticmethod
    def assert_email_unique(email: str, existing_users: list[User]) -> None:
        """
        Raise DomainValidationError if the email is already taken.

        The caller (use case) is responsible for fetching `existing_users`
        from the repository before invoking this check.
        """
        normalised = email.strip().lower()
        for user in existing_users:
            if str(user.email) == normalised:
                raise DomainValidationError(
                    f"A user with email {email!r} already exists."
                )

    @staticmethod
    def assert_can_promote_to_admin(
        requesting_user: User,
        target_user: User,
    ) -> None:
        """
        Only an active admin may promote another user to the admin role.

        Raises DomainValidationError if the requesting user lacks the
        necessary privileges.
        """
        if not requesting_user.is_active:
            raise DomainValidationError(
                "Inactive users cannot perform administrative actions."
            )
        if not requesting_user.role.is_admin():
            raise DomainValidationError(
                "Only admins can promote users to the admin role."
            )
        if target_user.id == requesting_user.id:
            raise DomainValidationError(
                "An admin cannot modify their own role via this operation."
            )

    @staticmethod
    def assert_can_deactivate(
        requesting_user: User,
        target_user: User,
    ) -> None:
        """
        A user may deactivate themselves, or an admin may deactivate anyone.

        Raises DomainValidationError on invalid combinations.
        """
        is_self = requesting_user.id == target_user.id
        is_admin = requesting_user.role.is_admin()

        if not is_self and not is_admin:
            raise DomainValidationError(
                "Only an admin or the user themselves can deactivate an account."
            )
        if not target_user.is_active:
            raise DomainValidationError("Target user is already inactive.")

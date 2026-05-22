"""
Unit tests for the User domain entity.

Tests ONLY domain logic — no database, no HTTP, no framework.
"""

import pytest

from src.domain.entities.user import User
from src.domain.exceptions import DomainValidationError
from src.domain.value_objects.user_role import UserRole


class TestUserCreate:
    def test_creates_user_with_valid_data(self) -> None:
        user = User.create(
            email="alice@example.com",
            full_name="Alice Smith",
            role="member",
        )
        assert user.email.value == "alice@example.com"
        assert user.full_name == "Alice Smith"
        assert user.role == UserRole.MEMBER
        assert user.is_active is True
        assert user.id is not None

    def test_normalises_email_to_lowercase(self) -> None:
        user = User.create(email="ALICE@EXAMPLE.COM", full_name="Alice")
        assert user.email.value == "alice@example.com"

    def test_raises_on_invalid_email(self) -> None:
        with pytest.raises(ValueError):
            User.create(email="not-an-email", full_name="Alice")

    def test_raises_on_empty_full_name(self) -> None:
        with pytest.raises(DomainValidationError):
            User.create(email="alice@example.com", full_name="   ")

    def test_raises_on_full_name_too_long(self) -> None:
        with pytest.raises(DomainValidationError):
            User.create(email="alice@example.com", full_name="a" * 121)

    def test_raises_on_invalid_role(self) -> None:
        with pytest.raises(DomainValidationError):
            User.create(email="alice@example.com", full_name="Alice", role="superuser")


class TestUserDeactivate:
    def test_deactivates_active_user(self) -> None:
        user = User.create(email="alice@example.com", full_name="Alice")
        user.deactivate()
        assert user.is_active is False

    def test_raises_if_already_inactive(self) -> None:
        user = User.create(email="alice@example.com", full_name="Alice")
        user.deactivate()
        with pytest.raises(DomainValidationError):
            user.deactivate()

    def test_reactivates_inactive_user(self) -> None:
        user = User.create(email="alice@example.com", full_name="Alice")
        user.deactivate()
        user.activate()
        assert user.is_active is True


class TestUserEquality:
    def test_same_id_are_equal(self) -> None:
        user_a = User.create(email="a@example.com", full_name="A")
        user_b = User.create(email="b@example.com", full_name="B")
        # Manually set same ID to test equality
        object.__setattr__(user_b, "id", user_a.id)  # type: ignore[arg-type]
        assert user_a == user_b

    def test_different_ids_are_not_equal(self) -> None:
        user_a = User.create(email="a@example.com", full_name="A")
        user_b = User.create(email="b@example.com", full_name="B")
        assert user_a != user_b

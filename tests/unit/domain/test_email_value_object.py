"""
Unit tests for the Email value object.
"""

import pytest

from src.domain.value_objects.email import Email


class TestEmail:
    def test_creates_valid_email(self) -> None:
        email = Email("alice@example.com")
        assert email.value == "alice@example.com"

    def test_normalises_to_lowercase(self) -> None:
        email = Email("ALICE@EXAMPLE.COM")
        assert email.value == "alice@example.com"

    def test_strips_whitespace(self) -> None:
        email = Email("  alice@example.com  ")
        assert email.value == "alice@example.com"

    def test_raises_on_empty_string(self) -> None:
        with pytest.raises(ValueError):
            Email("")

    def test_raises_on_missing_at(self) -> None:
        with pytest.raises(ValueError):
            Email("notanemail.com")

    def test_raises_on_missing_domain(self) -> None:
        with pytest.raises(ValueError):
            Email("user@")

    def test_domain_property(self) -> None:
        email = Email("alice@example.com")
        assert email.domain == "example.com"

    def test_local_part_property(self) -> None:
        email = Email("alice@example.com")
        assert email.local_part == "alice"

    def test_equality_with_another_email(self) -> None:
        assert Email("alice@example.com") == Email("ALICE@EXAMPLE.COM")

    def test_equality_with_string(self) -> None:
        assert Email("alice@example.com") == "alice@example.com"

    def test_hash_equality(self) -> None:
        assert hash(Email("alice@example.com")) == hash(Email("ALICE@EXAMPLE.COM"))

"""
Email value object — src/domain/value_objects/email.py

Value Objects are immutable and equality is determined by value, not identity.
This object guarantees that any Email instance holds a syntactically valid
email address.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

import re


# RFC-5322 simplified pattern — good enough for production use-cases
# without a third-party library.
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"
)


class Email:
    """
    Immutable value object representing a validated e-mail address.

    Raises ValueError on construction if the address is invalid.
    """

    __slots__ = ("_value",)

    def __init__(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValueError("Email value must be a string.")
        normalised = value.strip().lower()
        if not normalised:
            raise ValueError("Email address must not be empty.")
        if not _EMAIL_RE.match(normalised):
            raise ValueError(f"Invalid email address: {value!r}")
        self._value = normalised

    # ------------------------------------------------------------------ #
    #  Properties                                                          #
    # ------------------------------------------------------------------ #

    @property
    def value(self) -> str:
        return self._value

    @property
    def domain(self) -> str:
        """Return the domain part of the address (after the @)."""
        return self._value.split("@", 1)[1]

    @property
    def local_part(self) -> str:
        """Return the local part of the address (before the @)."""
        return self._value.split("@", 1)[0]

    # ------------------------------------------------------------------ #
    #  Equality / hashing (value semantics)                               #
    # ------------------------------------------------------------------ #

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Email):
            return self._value == other._value
        if isinstance(other, str):
            return self._value == other.strip().lower()
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._value)

    def __str__(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return f"Email({self._value!r})"

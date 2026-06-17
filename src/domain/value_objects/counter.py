"""
Counter value object — src/domain/value_objects/counter.py

Represents a bounded, integer counter as an immutable value object.
The core business logic for changing the counter lives here:
incrementing and decrementing by a configured step while never
crossing the optional min / max boundaries.

Because the object is immutable, ``increment`` and ``decrement`` return
a brand-new ``Counter`` instead of mutating the original — callers always
receive the new state and the previous state is left untouched.

LAYER: domain — imports NOTHING from outside this package.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional

from src.domain.exceptions import DomainValidationError


@dataclass(frozen=True)
class Counter:
    """
    Immutable, bounded counter.

    Attributes:
      value:     the current count.
      step:      the amount added/removed by one increment/decrement (> 0).
      min_value: optional inclusive lower bound (``None`` means unbounded).
      max_value: optional inclusive upper bound (``None`` means unbounded).

    Equality is by value (frozen dataclass), matching value-object semantics.
    All invariants are enforced in ``__post_init__`` so a Counter can never
    exist in an invalid state.
    """

    value: int = 0
    step: int = 1
    min_value: Optional[int] = None
    max_value: Optional[int] = None

    # ------------------------------------------------------------------ #
    #  Invariants                                                          #
    # ------------------------------------------------------------------ #

    def __post_init__(self) -> None:
        if not isinstance(self.value, int) or isinstance(self.value, bool):
            raise DomainValidationError("value must be an integer.")
        if not isinstance(self.step, int) or isinstance(self.step, bool):
            raise DomainValidationError("step must be an integer.")
        if self.step <= 0:
            raise DomainValidationError("step must be a positive integer.")

        for name, bound in (("min_value", self.min_value), ("max_value", self.max_value)):
            if bound is not None and (not isinstance(bound, int) or isinstance(bound, bool)):
                raise DomainValidationError(f"{name} must be an integer or None.")

        if (
            self.min_value is not None
            and self.max_value is not None
            and self.min_value > self.max_value
        ):
            raise DomainValidationError(
                "min_value must not be greater than max_value."
            )

        if self.min_value is not None and self.value < self.min_value:
            raise DomainValidationError(
                "value must not be below min_value."
            )
        if self.max_value is not None and self.value > self.max_value:
            raise DomainValidationError(
                "value must not be above max_value."
            )

    # ------------------------------------------------------------------ #
    #  Domain behaviour                                                    #
    # ------------------------------------------------------------------ #

    def increment(self) -> "Counter":
        """
        Return a new Counter increased by ``step``.

        The result is clamped to ``max_value`` when a maximum is set, so the
        counter never exceeds its upper boundary. The original is unchanged.
        """
        new_value = self.value + self.step
        if self.max_value is not None and new_value > self.max_value:
            new_value = self.max_value
        return replace(self, value=new_value)

    def decrement(self) -> "Counter":
        """
        Return a new Counter decreased by ``step``.

        The result is clamped to ``min_value`` when a minimum is set, so the
        counter never goes below its lower boundary. The original is unchanged.
        """
        new_value = self.value - self.step
        if self.min_value is not None and new_value < self.min_value:
            new_value = self.min_value
        return replace(self, value=new_value)

    # ------------------------------------------------------------------ #
    #  Convenience                                                         #
    # ------------------------------------------------------------------ #

    @property
    def is_at_max(self) -> bool:
        """True when the counter sits on its upper boundary."""
        return self.max_value is not None and self.value >= self.max_value

    @property
    def is_at_min(self) -> bool:
        """True when the counter sits on its lower boundary."""
        return self.min_value is not None and self.value <= self.min_value

    def __str__(self) -> str:
        return str(self.value)

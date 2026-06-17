"""
Unit tests for the Counter value object.
"""

import pytest

from src.domain.exceptions import DomainValidationError
from src.domain.value_objects.counter import Counter


class TestCounterConstruction:
    def test_defaults(self) -> None:
        counter = Counter()
        assert counter.value == 0
        assert counter.step == 1
        assert counter.min_value is None
        assert counter.max_value is None

    def test_rejects_non_positive_step(self) -> None:
        with pytest.raises(DomainValidationError):
            Counter(step=0)
        with pytest.raises(DomainValidationError):
            Counter(step=-1)

    def test_rejects_min_greater_than_max(self) -> None:
        with pytest.raises(DomainValidationError):
            Counter(value=5, min_value=10, max_value=0)

    def test_rejects_initial_value_below_min(self) -> None:
        with pytest.raises(DomainValidationError):
            Counter(value=-1, min_value=0)

    def test_rejects_initial_value_above_max(self) -> None:
        with pytest.raises(DomainValidationError):
            Counter(value=11, max_value=10)

    def test_rejects_bool_value(self) -> None:
        with pytest.raises(DomainValidationError):
            Counter(value=True)


class TestIncrement:
    def test_increments_by_step(self) -> None:
        # AC1: increment increases by the configured step
        assert Counter(value=0, step=3).increment().value == 3

    def test_does_not_exceed_max(self) -> None:
        # AC3: counter does not exceed max boundary
        assert Counter(value=9, step=5, max_value=10).increment().value == 10

    def test_stays_at_max_when_already_there(self) -> None:
        assert Counter(value=10, step=1, max_value=10).increment().value == 10

    def test_unbounded_when_no_max(self) -> None:
        assert Counter(value=1_000_000, step=1).increment().value == 1_000_001

    def test_does_not_mutate_original(self) -> None:
        # AC5: returns new state without mutating the original
        original = Counter(value=0, step=1)
        result = original.increment()
        assert original.value == 0
        assert result.value == 1
        assert result is not original


class TestDecrement:
    def test_decrements_by_step(self) -> None:
        # AC2: decrement decreases by the configured step
        assert Counter(value=10, step=3).decrement().value == 7

    def test_does_not_go_below_min(self) -> None:
        # AC4: counter does not go below min boundary
        assert Counter(value=1, step=5, min_value=0).decrement().value == 0

    def test_stays_at_min_when_already_there(self) -> None:
        assert Counter(value=0, step=1, min_value=0).decrement().value == 0

    def test_unbounded_when_no_min(self) -> None:
        assert Counter(value=0, step=1).decrement().value == -1

    def test_does_not_mutate_original(self) -> None:
        # AC5: returns new state without mutating the original
        original = Counter(value=5, step=1, min_value=0)
        result = original.decrement()
        assert original.value == 5
        assert result.value == 4
        assert result is not original


class TestBoundaryHelpers:
    def test_is_at_max(self) -> None:
        assert Counter(value=10, max_value=10).is_at_max is True
        assert Counter(value=9, max_value=10).is_at_max is False
        assert Counter(value=9).is_at_max is False

    def test_is_at_min(self) -> None:
        assert Counter(value=0, min_value=0).is_at_min is True
        assert Counter(value=1, min_value=0).is_at_min is False
        assert Counter(value=0).is_at_min is False


class TestValueSemantics:
    def test_equality_by_value(self) -> None:
        assert Counter(value=3, step=2) == Counter(value=3, step=2)
        assert Counter(value=3, step=2) != Counter(value=4, step=2)

    def test_preserves_configuration_across_operations(self) -> None:
        counter = Counter(value=0, step=2, min_value=0, max_value=10)
        result = counter.increment()
        assert result.step == 2
        assert result.min_value == 0
        assert result.max_value == 10

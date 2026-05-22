"""
User DTOs — src/application/dtos/user_dtos.py

Data Transfer Objects are plain data containers that cross layer
boundaries.  They have no behaviour — only structure.

Input DTOs:  carry validated data INTO a use case.
Output DTOs: carry data OUT of a use case to the interface layer.

LAYER: application — may import from domain/ and application/ only.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


# ── Input DTOs ────────────────────────────────────────────────────────────── #


@dataclass(frozen=True)
class CreateUserInputDTO:
    """Input for the CreateUserUseCase."""

    email: str
    full_name: str
    role: str = "member"


@dataclass(frozen=True)
class GetUserInputDTO:
    """Input for the GetUserUseCase — fetch by primary key."""

    user_id: str


@dataclass(frozen=True)
class ListUsersInputDTO:
    """Input for the ListUsersUseCase."""

    limit: int = 50
    offset: int = 0
    active_only: bool = False


@dataclass(frozen=True)
class UpdateUserInputDTO:
    """Input for the UpdateUserUseCase — all fields are optional."""

    user_id: str
    full_name: Optional[str] = None
    role: Optional[str] = None


@dataclass(frozen=True)
class DeactivateUserInputDTO:
    """Input for the DeactivateUserUseCase."""

    requesting_user_id: str
    target_user_id: str


# ── Output DTOs ───────────────────────────────────────────────────────────── #


@dataclass(frozen=True)
class UserOutputDTO:
    """Represents a user returned from any use case."""

    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class UserListOutputDTO:
    """Wraps a paginated list of users."""

    items: list[UserOutputDTO]
    total: int
    limit: int
    offset: int

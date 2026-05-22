"""
Users router — src/interfaces/api/routers/users.py

Thin HTTP controller for the /api/users resource.

Responsibility:
  1. Deserialise & validate the HTTP request (Pydantic schemas).
  2. Build the appropriate input DTO.
  3. Call the correct use case.
  4. Serialise the output DTO into an HTTP response.

No business logic here — just translation.

LAYER: interfaces — imports only from application/ and framework.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos.user_dtos import (
    CreateUserInputDTO,
    DeactivateUserInputDTO,
    GetUserInputDTO,
    ListUsersInputDTO,
    UpdateUserInputDTO,
    UserListOutputDTO,
    UserOutputDTO,
)
from src.application.use_cases.create_user import CreateUserUseCase
from src.application.use_cases.deactivate_user import DeactivateUserUseCase
from src.application.use_cases.get_user import GetUserUseCase
from src.application.use_cases.list_users import ListUsersUseCase
from src.application.use_cases.update_user import UpdateUserUseCase

from src.infrastructure.database.connection import get_db_session
from src.infrastructure.repositories.sqlalchemy_user_repository import (
    SQLAlchemyUserRepository,
)

router = APIRouter(prefix="/users", tags=["Users"])


# ── Pydantic request / response schemas ────────────────────────────────────── #
# These are interface-layer concerns only — they never appear in application/.


class CreateUserRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=120)
    role: str = Field(default="member", pattern="^(admin|member|viewer)$")


class UpdateUserRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    role: Optional[str] = Field(default=None, pattern="^(admin|member|viewer)$")


class UserResponse(BaseModel):
    """Serialised representation of a user returned from the API."""

    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: str
    updated_at: str

    @classmethod
    def from_dto(cls, dto: UserOutputDTO) -> "UserResponse":
        return cls(
            id=dto.id,
            email=dto.email,
            full_name=dto.full_name,
            role=dto.role,
            is_active=dto.is_active,
            created_at=dto.created_at.isoformat(),
            updated_at=dto.updated_at.isoformat(),
        )


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int
    limit: int
    offset: int


# ── Dependency helpers ─────────────────────────────────────────────────────── #


def get_user_repository(
    session: AsyncSession = Depends(get_db_session),
) -> SQLAlchemyUserRepository:
    return SQLAlchemyUserRepository(session)


# ── Routes ─────────────────────────────────────────────────────────────────── #


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
)
async def create_user(
    body: CreateUserRequest,
    repo: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> UserResponse:
    """Register a new user in the system."""
    use_case = CreateUserUseCase(user_repository=repo)
    dto = CreateUserInputDTO(
        email=body.email,
        full_name=body.full_name,
        role=body.role,
    )
    result = await use_case.execute(dto)
    return UserResponse.from_dto(result)


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List users",
)
async def list_users(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    active_only: bool = Query(default=False),
    repo: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> UserListResponse:
    """Return a paginated list of users."""
    use_case = ListUsersUseCase(user_repository=repo)
    dto = ListUsersInputDTO(limit=limit, offset=offset, active_only=active_only)
    result = await use_case.execute(dto)
    return UserListResponse(
        items=[UserResponse.from_dto(u) for u in result.items],
        total=result.total,
        limit=result.limit,
        offset=result.offset,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID",
)
async def get_user(
    user_id: str,
    repo: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> UserResponse:
    """Retrieve a single user by their unique ID."""
    use_case = GetUserUseCase(user_repository=repo)
    dto = GetUserInputDTO(user_id=user_id)
    result = await use_case.execute(dto)
    return UserResponse.from_dto(result)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user",
)
async def update_user(
    user_id: str,
    body: UpdateUserRequest,
    repo: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> UserResponse:
    """Update mutable user fields (full_name, role)."""
    use_case = UpdateUserUseCase(user_repository=repo)
    dto = UpdateUserInputDTO(
        user_id=user_id,
        full_name=body.full_name,
        role=body.role,
    )
    result = await use_case.execute(dto)
    return UserResponse.from_dto(result)


@router.post(
    "/{user_id}/deactivate",
    response_model=UserResponse,
    summary="Deactivate a user",
)
async def deactivate_user(
    user_id: str,
    requesting_user_id: str = Query(..., description="ID of the user making the request"),
    repo: SQLAlchemyUserRepository = Depends(get_user_repository),
) -> UserResponse:
    """
    Soft-delete a user by marking them inactive.

    Requires the requesting user to be either the target user themselves
    or an admin.
    """
    use_case = DeactivateUserUseCase(user_repository=repo)
    dto = DeactivateUserInputDTO(
        requesting_user_id=requesting_user_id,
        target_user_id=user_id,
    )
    result = await use_case.execute(dto)
    return UserResponse.from_dto(result)

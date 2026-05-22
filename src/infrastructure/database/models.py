"""
ORM Models — src/infrastructure/database/models.py

SQLAlchemy table definitions.  These models are infrastructure concerns
only — they must NEVER be passed into domain or application layers.
The repository implementation maps between these models and domain entities.

LAYER: infrastructure.
"""

from __future__ import annotations

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base, TimestampMixin


class UserModel(Base, TimestampMixin):
    """
    ORM model for the `users` table.

    Deliberately kept separate from the domain User entity.
    The repository translates between them.
    """

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(
        String(20), nullable=False, default="member"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    def __repr__(self) -> str:
        return (
            f"UserModel(id={self.id!r}, email={self.email!r}, "
            f"role={self.role!r}, is_active={self.is_active!r})"
        )

"""
SQLAlchemy declarative base — src/infrastructure/database/base.py

All ORM models must inherit from `Base`.  This module also provides
the shared `TimestampMixin` for created_at / updated_at columns.

LAYER: infrastructure — ORM annotations live here, NEVER in domain.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


class TimestampMixin:
    """
    Adds `created_at` and `updated_at` columns that are managed
    automatically by the database.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

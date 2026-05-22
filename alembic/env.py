"""
Alembic migration environment.

Configured to use synchronous psycopg2 for running migrations
(Alembic does not support async engines natively).

Run migrations:
    alembic upgrade head

Generate a new migration:
    alembic revision --autogenerate -m "your message"
"""

from __future__ import annotations

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

# Import all models so Alembic can detect schema changes.
from src.infrastructure.database.base import Base
from src.infrastructure.database.models import UserModel  # noqa: F401

# ── Alembic config ─────────────────────────────────────────────────────────── #

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Override sqlalchemy.url from environment variable if set.
database_url = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/anthropic_test",
)
# Ensure we use the sync psycopg2 driver for Alembic.
database_url = database_url.replace("postgresql+asyncpg://", "postgresql+psycopg2://")
database_url = database_url.replace("postgresql://", "postgresql+psycopg2://")
config.set_main_option("sqlalchemy.url", database_url)

target_metadata = Base.metadata


# ── Migration runners ──────────────────────────────────────────────────────── #


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode (emit SQL to stdout).
    Useful for generating SQL scripts without a live DB connection.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against a live database connection."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

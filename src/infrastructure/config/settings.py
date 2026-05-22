"""
Application settings — src/infrastructure/config/settings.py

Centralises all environment variable access for the infrastructure layer.
Domain and application layers must NEVER import from here.

LAYER: infrastructure — process.env access lives here and only here.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    """
    Immutable settings object populated from environment variables.

    Defaults are provided for local development; production deployments
    must set proper values via the environment or .env file.
    """

    # ── Database ──────────────────────────────────────────────────────── #
    database_url: str = field(
        default_factory=lambda: os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg2://postgres:postgres@localhost:5432/anthropic_test",
        )
    )
    async_database_url: str = field(
        default_factory=lambda: os.environ.get(
            "ASYNC_DATABASE_URL",
            "postgresql+asyncpg://postgres:postgres@localhost:5432/anthropic_test",
        )
    )

    # ── Application ───────────────────────────────────────────────────── #
    secret_key: str = field(
        default_factory=lambda: os.environ.get("SECRET_KEY", "dev-secret-key-CHANGE-ME")
    )
    app_env: str = field(
        default_factory=lambda: os.environ.get("APP_ENV", "development")
    )
    app_port: int = field(
        default_factory=lambda: int(os.environ.get("APP_PORT", "8000"))
    )
    log_level: str = field(
        default_factory=lambda: os.environ.get("LOG_LEVEL", "INFO")
    )

    # ── Derived helpers ───────────────────────────────────────────────── #

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Return the cached Settings singleton.

    Using lru_cache ensures the env vars are read once at startup
    and the same object is reused on every call.
    """
    return Settings()

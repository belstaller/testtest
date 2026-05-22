"""
FastAPI application entry point — src/interfaces/api/main.py

Creates the FastAPI app, registers routers, and wires up middleware.
This is the ONLY file that should be referenced by uvicorn.

LAYER: interfaces — thin orchestration, no business logic.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.interfaces.api.routers import health, users
from src.interfaces.api.exception_handlers import register_exception_handlers

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Application factory — creates and configures the FastAPI instance."""

    app = FastAPI(
        title="anthropic test API",
        description=(
            "Production-ready REST API built with FastAPI + PostgreSQL, "
            "following Clean Architecture principles."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # ── CORS ──────────────────────────────────────────────────────────── #
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",   # Next.js dev server
            "http://frontend:3000",    # Docker network alias
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Exception handlers ────────────────────────────────────────────── #
    register_exception_handlers(app)

    # ── Routers ───────────────────────────────────────────────────────── #
    app.include_router(health.router)
    app.include_router(users.router, prefix="/api")

    # ── Startup / shutdown events ─────────────────────────────────────── #
    @app.on_event("startup")
    async def on_startup() -> None:
        logger.info("anthropic test API starting up...")

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        logger.info("anthropic test API shutting down...")

    return app


# Module-level app instance consumed by uvicorn:
#   uvicorn src.interfaces.api.main:app --reload
app = create_app()

"""
Exception handlers — src/interfaces/api/exception_handlers.py

Maps domain/application exceptions to appropriate HTTP responses.
HTTP status codes are decided HERE, in the interfaces layer —
never in use cases.

LAYER: interfaces — translates exceptions into HTTP responses.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    DomainConflictError,
    DomainError,
    DomainValidationError,
    EntityNotFoundError,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all domain exception → HTTP status mappings."""

    @app.exception_handler(EntityNotFoundError)
    async def handle_not_found(
        request: Request, exc: EntityNotFoundError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DomainValidationError)
    async def handle_validation_error(
        request: Request, exc: DomainValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DomainConflictError)
    async def handle_conflict(
        request: Request, exc: DomainConflictError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc)},
        )

    @app.exception_handler(DomainError)
    async def handle_domain_error(
        request: Request, exc: DomainError
    ) -> JSONResponse:
        # Catch-all for any unhandled domain errors.
        logger.warning("Unhandled domain error: %s", exc)
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception("Unexpected error on %s %s", request.method, request.url)
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected error occurred."},
        )

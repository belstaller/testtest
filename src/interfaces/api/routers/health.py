"""
Health router — src/interfaces/api/routers/health.py

Provides a simple liveness endpoint used by Docker health checks,
load balancers, and monitoring tools.

LAYER: interfaces — no use case needed; pure infrastructure check.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=["Health"])


@router.get("/health", summary="Liveness check")
async def health_check() -> JSONResponse:
    """
    Returns 200 OK if the API process is running.

    For a full readiness check (DB connectivity, etc.), a separate
    `/ready` endpoint would query the database.
    """
    return JSONResponse(
        status_code=200,
        content={"status": "ok", "service": "anthropic-test-api"},
    )

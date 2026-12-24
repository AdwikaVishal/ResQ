from fastapi import APIRouter, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1 import assignments, auth, dashboard, incidents, resources, responders, voice  # noqa: E402
from app.core.config import settings
from app.db.session import engine

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(incidents.router, prefix="/incidents", tags=["incidents"])
router.include_router(resources.router, prefix="/resources", tags=["resources"])
router.include_router(assignments.router, prefix="/assignments", tags=["assignments"])
router.include_router(responders.router, prefix="/responders", tags=["responders"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
router.include_router(voice.router, prefix="/voice", tags=["voice"])


@router.get("/health", tags=["health"])
def health():
    return {"status": "ok", "service": settings.app_name, "env": settings.app_env}


@router.get("/ready", tags=["health"])
def readiness():
    """Readiness check for the API's required database dependency."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail={"status": "not_ready", "database": "unavailable"},
        ) from None
    return {"status": "ready", "database": "ready"}


__all__ = ["router"]

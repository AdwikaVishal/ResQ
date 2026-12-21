from fastapi import APIRouter

from app.api.v1 import auth, incidents, resources, assignments  # noqa: E402

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(incidents.router, prefix="/incidents", tags=["incidents"])
router.include_router(resources.router, prefix="/resources", tags=["resources"])
router.include_router(assignments.router, prefix="/assignments", tags=["assignments"])

__all__ = ["router"]
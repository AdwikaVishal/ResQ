from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.api.v1 import router as v1_router
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("resq.app")


def _error_response(code: str, message: str, status_code: int, details=None, request_id: str | None = None):
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message, "details": details or [], "request_id": request_id}},
    )


def create_app() -> FastAPI:
    app = FastAPI(title="RESQ API", version="0.1.0")

    production = settings.app_env.strip().lower() in {"prod", "production"}
    origins = [
        origin.strip()
        for origin in (settings.cors_origins or "").split(",")
        if origin.strip()
    ]
    if not production and not origins:
        origins = ["http://localhost:5173"]
    if production and not origins:
        raise RuntimeError("CORS_ORIGINS must be configured in production")
    if "*" in origins:
        raise RuntimeError("CORS_ORIGINS cannot contain a wildcard when credentials are enabled")

    if production and not (settings.trusted_hosts or "").strip():
        raise RuntimeError("TRUSTED_HOSTS must be configured in production")
    trusted_hosts = [
        host.strip()
        for host in (settings.trusted_hosts or "localhost,127.0.0.1,testserver").split(",")
        if host.strip()
    ]
    if production and "*" in trusted_hosts:
        raise RuntimeError("TRUSTED_HOSTS cannot contain a wildcard in production")

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=trusted_hosts)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(x) for x in err.get("loc", [])), "issue": err.get("msg")}
            for err in exc.errors()
        ]
        return _error_response("VALIDATION_ERROR", "Invalid request", status.HTTP_422_UNPROCESSABLE_ENTITY, details)

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return _error_response("HTTP_ERROR", str(exc.detail), exc.status_code)

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception):
        # Exception strings can contain request/configuration details. Keep the
        # log useful without risking credentials in an error message.
        logger.error("unhandled_error", error_type=type(exc).__name__)
        return _error_response("INTERNAL_ERROR", "Internal server error", status.HTTP_500_INTERNAL_SERVER_ERROR)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": settings.app_name, "env": settings.app_env}

    app.include_router(v1_router, prefix="/api/v1")

    return app


app = create_app()

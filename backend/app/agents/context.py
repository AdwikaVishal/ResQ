from typing import Any

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models import User

from .schemas import AgentContext, AuthenticatedUser


def resolve_language(raw: str | None) -> str:
    if not raw:
        return "en"
    key = raw.strip().lower()
    from .schemas import DEFAULT_LANGUAGE, LANGUAGE_ALIASES, SUPPORTED_LANGUAGES
    mapped = LANGUAGE_ALIASES.get(key)
    if mapped and mapped in SUPPORTED_LANGUAGES:
        return mapped
    if key in SUPPORTED_LANGUAGES:
        return key
    return DEFAULT_LANGUAGE


def build_authenticated_user(user: User) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=user.id,
        email=user.email,
        role=user.role.value if hasattr(user.role, "value") else str(user.role),
        full_name=user.full_name,
        phone=user.phone,
        is_active=user.is_active,
    )


def load_context_from_init(
    init: dict[str, Any],
    session_id: str = "",
    agent_id: str | None = None,
) -> AgentContext:
    user_id = init.get("user_id")
    user_role = init.get("user_role")
    language = resolve_language(init.get("language"))

    ctx = AgentContext(
        session_id=session_id,
        agent_id=agent_id,
        preferred_language=language,
    )

    if user_id is not None:
        try:
            from uuid import UUID as _UUID
            uid = _UUID(str(user_id))
        except (ValueError, AttributeError):
            uid = None

        if uid is not None:
            db: Session = SessionLocal()
            try:
                user = db.get(User, uid)
                if user and user.is_active:
                    ctx.user = build_authenticated_user(user)
                    if user_role and str(user.role) != str(user_role):
                        ctx.user = build_authenticated_user(user)
            finally:
                db.close()

    return ctx


def require_authenticated(ctx: AgentContext) -> AuthenticatedUser:
    if ctx.user is None:
        raise PermissionError("Not authenticated")
    return ctx.user


def require_dispatcher(ctx: AgentContext) -> AuthenticatedUser:
    user = require_authenticated(ctx)
    if user.role != "DISPATCHER":
        raise PermissionError("Dispatcher role required")
    return user


def user_can_read_incident(ctx: AgentContext, incident_reporter_id: Any) -> bool:
    if ctx.user is None:
        return False
    if ctx.user.role in ("DISPATCHER", "RESPONDER"):
        return True
    try:
        return str(ctx.user.id) == str(incident_reporter_id)
    except Exception:
        return False

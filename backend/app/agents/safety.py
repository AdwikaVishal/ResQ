from typing import Any

from app.models import Incident, IncidentStatus, UserRole

from .schemas import AuthenticatedUser

# ---------------------------------------------------------------- confirmation

CONSEQUENTIAL_ACTIONS = {
    "create_incident_report",
    "prepare_assignment",
}

EMERGENCY_KEYWORDS_EN = {
    "immediate danger",
    "life threatening",
    "life-threatening",
    "urgent rescue",
    "trapped",
    "unconscious",
    "bleeding",
    "fire",
    "explosion",
    "building collapse",
}

EMERGENCY_KEYWORDS_HI = {
    "तुरंत खतरा",
    "जान का खतरा",
    "तुरंत बचाव",
    "फंसा हुआ",
    "बेहोश",
    "खून बह रहा",
    "आग",
    "विस्फोट",
    "इमारत ढह गई",
}

EMERGENCY_ADVICE_EN = (
    "If you are in immediate danger, please call official emergency services "
    "right away. This assistant can help you file an incident report, "
    "but it cannot dispatch rescue teams or contact emergency services for you."
)

EMERGENCY_ADVICE_HI = (
    "यदि आपको तुरंत खतरा है, तो कृपया तुरंत आधिकारिक आपातकालीन सेवाओं को कॉल करें। "
    "यह सहायक आपकी घटना रिपोर्ट दर्ज करने में मदद कर सकता है, "
    "लेकिन यह बचाव दल नहीं भेज सकता और आपकी ओर से आपातकालीन सेवाओं से संपर्क नहीं कर सकता।"
)


def is_emergency(text: str, language: str = "en") -> bool:
    lowered = text.lower()
    keywords = EMERGENCY_KEYWORDS_HI if language == "hi" else EMERGENCY_KEYWORDS_EN
    return any(k in lowered for k in keywords)


def emergency_advice(language: str = "en") -> str:
    return EMERGENCY_ADVICE_HI if language == "hi" else EMERGENCY_ADVICE_EN


def requires_confirmation(action_name: str) -> bool:
    return action_name in CONSEQUENTIAL_ACTIONS


# ---------------------------------------------------------------- authorization

class SafetyError(Exception):
    pass


def enforce_authenticated(user: AuthenticatedUser | None) -> AuthenticatedUser:
    if user is None or not user.is_active:
        raise SafetyError("Not authenticated")
    return user


def enforce_dispatcher(user: AuthenticatedUser | None) -> AuthenticatedUser:
    user = enforce_authenticated(user)
    if user.role != UserRole.DISPATCHER.value:
        raise SafetyError("Dispatcher role required")
    return user


def enforce_incident_owner_or_dispatcher(
    user: AuthenticatedUser | None,
    reporter_id: Any,
) -> AuthenticatedUser:
    user = enforce_authenticated(user)
    if user.role in (UserRole.DISPATCHER.value, UserRole.RESPONDER.value):
        return user
    if str(user.id) != str(reporter_id):
        raise SafetyError("Not your incident")
    return user


def validate_uuid(value: str, field_name: str = "id") -> str:
    from uuid import UUID as _UUID
    try:
        _UUID(str(value))
    except (ValueError, AttributeError, TypeError) as exc:
        raise SafetyError(f"Invalid {field_name}: {value}") from exc
    return str(value)


def validate_coordinates(latitude: float, longitude: float) -> None:
    if not (-90.0 <= latitude <= 90.0):
        raise SafetyError(f"Invalid latitude: {latitude}")
    if not (-180.0 <= longitude <= 180.0):
        raise SafetyError(f"Invalid longitude: {longitude}")


def validate_category(category: str) -> str:
    allowed = {
        IncidentCategory.value
        for IncidentCategory in Incident.__table__.columns.category.type.enum_class  # type: ignore[attr-defined]
    } if hasattr(Incident.__table__.columns.category.type, "enum_class") else {
        "FLOOD", "FIRE", "EARTHQUAKE", "LANDSLIDE",
        "CYCLONE", "MEDICAL", "INFRASTRUCTURE", "OTHER",
    }
    upper = category.upper()
    if upper not in allowed:
        raise SafetyError(f"Invalid category: {category}")
    return upper


def validate_status(status: str) -> str:
    allowed = {
        IncidentStatus.REPORTED.value,
        IncidentStatus.UNDER_REVIEW.value,
        IncidentStatus.VERIFIED.value,
        IncidentStatus.ASSIGNED.value,
        IncidentStatus.IN_PROGRESS.value,
        IncidentStatus.RESOLVED.value,
        IncidentStatus.CLOSED.value,
    }
    upper = status.upper()
    if upper not in allowed:
        raise SafetyError(f"Invalid status: {status}")
    return upper

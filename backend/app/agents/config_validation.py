"""Configuration readiness validation for the RESQ Voqalize agent.

Distinguishes between missing, invalid, and fully configured integration
states without exposing credential values. Maintains fail-closed behaviour
when required credentials are absent.
"""

from enum import StrEnum
from typing import Any

from app.core.config import settings


class ReadinessState(StrEnum):
    """Configuration readiness classification."""

    NOT_CONFIGURED = "not_configured"  # No Voqalize credentials at all
    MISSING_VOQALIZE_CREDENTIALS = "missing_voqalize_credentials"
    MISSING_OPENAI_CREDENTIALS = "missing_openai_credentials"
    MISSING_BRAIN_CONFIG = "missing_brain_config"
    INVALID_CONFIGURATION = "invalid_configuration"
    EXTERNAL_SERVICE_UNAVAILABLE = "external_service_unavailable"
    FULLY_CONFIGURED = "fully_configured"


class ConfigReadinessResult:
    """Result of a configuration readiness check."""

    def __init__(
        self,
        state: ReadinessState,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.state = state
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        """Serialise without exposing credential values."""
        return {
            "state": self.state.value,
            "details": self.details,
        }


def check_voqalize_credentials() -> ConfigReadinessResult:
    """Check whether Voqalize agent credentials are configured.

    Returns a readiness result. Does not expose credential values — only
    presence/absence and format hints.
    """
    has_agent_id = bool(settings.voqalize_agent_id and settings.voqalize_agent_id.strip())
    has_agent_secret = bool(
        settings.voqalize_agent_secret and settings.voqalize_agent_secret.strip()
    )

    if not has_agent_id and not has_agent_secret:
        return ConfigReadinessResult(
            ReadinessState.MISSING_VOQALIZE_CREDENTIALS,
            {
                "agent_id_configured": False,
                "agent_secret_configured": False,
                "required_for": "sessions.connect and run_session authentication",
            },
        )

    if not has_agent_id:
        return ConfigReadinessResult(
            ReadinessState.MISSING_VOQALIZE_CREDENTIALS,
            {
                "agent_id_configured": False,
                "agent_secret_configured": True,
                "required_for": "sessions.connect and run_session authentication",
            },
        )

    if not has_agent_secret:
        return ConfigReadinessResult(
            ReadinessState.MISSING_VOQALIZE_CREDENTIALS,
            {
                "agent_id_configured": True,
                "agent_secret_configured": False,
                "required_for": "sessions.connect and run_session authentication",
            },
        )

    # Both present — check format hints without exposing values
    agent_id = settings.voqalize_agent_id.strip()
    agent_secret = settings.voqalize_agent_secret.strip()

    issues: list[str] = []
    if len(agent_id) < 4:
        issues.append("agent_id appears too short")
    if not agent_secret.startswith("sk_"):
        issues.append("agent_secret does not start with 'sk_' prefix")

    if issues:
        return ConfigReadinessResult(
            ReadinessState.INVALID_CONFIGURATION,
            {
                "agent_id_configured": True,
                "agent_secret_configured": True,
                "issues": issues,
            },
        )

    return ConfigReadinessResult(
        ReadinessState.FULLY_CONFIGURED,
        {
            "agent_id_configured": True,
            "agent_secret_configured": True,
        },
    )


def check_openai_credentials() -> ConfigReadinessResult:
    """Check whether OpenAI API key is configured for model inference."""
    has_key = bool(settings.openai_api_key and settings.openai_api_key.strip())

    if not has_key:
        return ConfigReadinessResult(
            ReadinessState.MISSING_OPENAI_CREDENTIALS,
            {
                "openai_api_key_configured": False,
                "required_for": "RESQBrain model inference (OpenAIBrain)",
            },
        )

    key = settings.openai_api_key.strip()
    issues: list[str] = []
    if not key.startswith("sk-"):
        issues.append("openai_api_key does not start with 'sk-' prefix")
    if len(key) < 20:
        issues.append("openai_api_key appears too short")

    if issues:
        return ConfigReadinessResult(
            ReadinessState.INVALID_CONFIGURATION,
            {
                "openai_api_key_configured": True,
                "issues": issues,
            },
        )

    return ConfigReadinessResult(
        ReadinessState.FULLY_CONFIGURED,
        {
            "openai_api_key_configured": True,
        },
    )


def check_brain_configuration() -> ConfigReadinessResult:
    """Check whether the brain URL is configured for inbound mode."""
    has_brain_url = bool(
        settings.voqalize_brain_url and settings.voqalize_brain_url.strip()
    )

    if not has_brain_url:
        return ConfigReadinessResult(
            ReadinessState.MISSING_BRAIN_CONFIG,
            {
                "brain_url_configured": False,
                "required_for": "Voqalize inbound mode (Voqalize dials the brain)",
                "alternative": "Cortex mode (serve() with cortex_url) does not require brain_url",
                "voice_route": "/api/v1/voice/voice",
            },
        )

    brain_url = settings.voqalize_brain_url.strip()
    issues: list[str] = []

    if not brain_url.startswith("wss://"):
        if brain_url.startswith("ws://"):
            issues.append("brain_url uses ws:// instead of wss:// (production requires wss://)")
        else:
            issues.append("brain_url must start with wss://")

    if issues:
        return ConfigReadinessResult(
            ReadinessState.INVALID_CONFIGURATION,
            {
                "brain_url_configured": True,
                "issues": issues,
            },
        )

    return ConfigReadinessResult(
        ReadinessState.FULLY_CONFIGURED,
        {
            "brain_url_configured": True,
        },
    )


def check_full_readiness() -> ConfigReadinessResult:
    """Run all readiness checks and return the most severe state.

    Precedence (most severe first):
    1. Missing Voqalize credentials
    2. Missing OpenAI credentials
    3. Invalid configuration (any)
    4. Missing brain config
    5. Fully configured
    """
    voqalize = check_voqalize_credentials()
    openai = check_openai_credentials()
    brain = check_brain_configuration()

    # Most severe state wins
    severity_order = {
        ReadinessState.MISSING_VOQALIZE_CREDENTIALS: 0,
        ReadinessState.MISSING_OPENAI_CREDENTIALS: 1,
        ReadinessState.INVALID_CONFIGURATION: 2,
        ReadinessState.MISSING_BRAIN_CONFIG: 3,
        ReadinessState.FULLY_CONFIGURED: 4,
    }

    results = [voqalize, openai, brain]
    worst = min(results, key=lambda r: severity_order[r.state])

    return ConfigReadinessResult(
        worst.state,
        {
            "voqalize": voqalize.to_dict(),
            "openai": openai.to_dict(),
            "brain": brain.to_dict(),
        },
    )


def is_voqalize_ready() -> bool:
    """Return True if Voqalize credentials are configured (for fail-closed gating)."""
    return check_voqalize_credentials().state == ReadinessState.FULLY_CONFIGURED


def is_openai_ready() -> bool:
    """Return True if OpenAI credentials are configured."""
    return check_openai_credentials().state == ReadinessState.FULLY_CONFIGURED


def is_brain_configured() -> bool:
    """Return True if brain URL is configured."""
    return check_brain_configuration().state == ReadinessState.FULLY_CONFIGURED

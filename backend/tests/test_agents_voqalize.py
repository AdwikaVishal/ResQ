"""Voqalize conformance tests for RESQ agent.

These tests drive the brain over the real wire in text mode using the SDK's
conformance harness. They are separated from mocked unit tests.

Note: full conversation flow (start_session / user_says) requires a real model
API key. These wire-level tests exercise server startup, session init, token
verification, action validation, language resolution, and safety rules without
depending on a model provider.
"""
from contextlib import asynccontextmanager
from uuid import uuid4

import pytest
from openai import AsyncOpenAI
from voqalize.conformance import (
    DirectConnection,
    VoqalizeDriver,
    brain_server,
    generate_keypair,
    mint_voqalize_token,
)

from app.agents.actions import is_supported_action
from app.agents.brain import RESQBrain
from app.agents.context import resolve_language
from app.agents.safety import (
    SafetyError,
    requires_confirmation,
    validate_coordinates,
    validate_uuid,
)


def _fake_client() -> AsyncOpenAI:
    """OpenAI client with a dummy key. Sufficient for brain construction."""
    return AsyncOpenAI(api_key="test-key-do-not-use")


# ---------------------------------------------------------------- harness helper

@asynccontextmanager
async def _driver_for_brain(session_id="s1", agent_id="agent_resq_test"):
    keypair = generate_keypair()
    async with brain_server(
        lambda: RESQBrain(client=_fake_client()),
        public_keys=keypair.public_pem,
    ) as server:
        token = mint_voqalize_token(
            private_key_pem=keypair.private_pem,
            session_id=session_id,
            agent_id=agent_id,
        )
        driver = None
        try:
            driver = VoqalizeDriver(
                DirectConnection(server.url, session_id, token=token),
                session_id=session_id,
                default_timeout=10.0,
            )
            await driver.open()
            yield driver
        finally:
            if driver is not None:
                await driver.end_session()


# ---------------------------------------------------------------- server / session init

@pytest.mark.asyncio
async def test_brain_server_starts_and_accepts_session():
    """The brain server binds and accepts a verified session connection."""
    async with _driver_for_brain() as driver:
        assert driver is not None


# ---------------------------------------------------------------- unsupported action rejection

def test_frontend_must_reject_unsupported_action():
    assert is_supported_action("ShowIncidentOnMap") is True
    assert is_supported_action("arbitrary_js") is False
    assert is_supported_action("NavigateToIncident") is True
    assert is_supported_action("OpenAssignmentReview") is True


# ---------------------------------------------------------------- invalid UUID rejection

def test_validate_uuid_rejects_invalid():
    with pytest.raises(SafetyError):
        validate_uuid("not-a-uuid", "incident_id")


def test_validate_uuid_accepts_valid():
    uid = uuid4()
    result = validate_uuid(str(uid), "incident_id")
    assert result == str(uid)


# ---------------------------------------------------------------- coordinate validation

def test_validate_coordinates_rejects_bad():
    with pytest.raises(SafetyError):
        validate_coordinates(91.0, 0.0)
    with pytest.raises(SafetyError):
        validate_coordinates(0.0, 181.0)


def test_validate_coordinates_accepts_good():
    validate_coordinates(28.6139, 77.2090)  # should not raise


# ---------------------------------------------------------------- Hindi language support

def test_resolve_language_hi():
    assert resolve_language("hi") == "hi"
    assert resolve_language("hindi") == "hi"
    assert resolve_language("हिन्दी") == "hi"

def test_resolve_language_en():
    assert resolve_language("en") == "en"
    assert resolve_language("english") == "en"

def test_resolve_language_unknown_defaults_en():
    assert resolve_language("xx") == "en"
    assert resolve_language(None) == "en"


# ---------------------------------------------------------------- duplicate protection note

def test_consequential_actions_require_confirmation():
    assert requires_confirmation("create_incident_report") is True
    assert requires_confirmation("prepare_assignment") is True
    assert requires_confirmation("search_incidents") is False

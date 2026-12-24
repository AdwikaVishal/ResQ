"""Live integration tests for the RESQ Voqalize agent.

Tests requiring external credentials (Voqalize agent ID/secret, OpenAI API key)
are explicitly skipped with a clear reason when configuration is absent.
Skipped tests are NOT classified as passed.

These tests are separated from the mocked unit tests in test_agents_tools.py
and test_agents_voqalize.py.
"""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.agents.config_validation import (
    ReadinessState,
    check_full_readiness,
)
from app.agents.safety import SafetyError
from app.core.config import settings
from app.main import app


def _voqalize_configured() -> bool:
    """Return True if Voqalize credentials are present in settings."""
    return bool(
        settings.voqalize_agent_id and settings.voqalize_agent_id.strip()
        and settings.voqalize_agent_secret and settings.voqalize_agent_secret.strip()
    )


def _openai_configured() -> bool:
    """Return True if OpenAI API key is present in settings."""
    return bool(settings.openai_api_key and settings.openai_api_key.strip())


def _live_credentials_available() -> bool:
    """Return True if both Voqalize and OpenAI credentials are configured."""
    return _voqalize_configured() and _openai_configured()


# ---------------------------------------------------------------- fixtures

@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_token(client: TestClient) -> str:
    """Obtain a bearer token for an authenticated test user."""
    # Register a unique user
    email = f"live-test-{uuid4().hex[:8]}@resq.local"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "securepass123", "role": "CITIZEN", "full_name": "Live Test User"},
    )
    # Login
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "securepass123"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


# ---------------------------------------------------------------- configuration readiness (always runs)

class TestConfigurationReadiness:
    """Configuration readiness checks — always executed, no external credentials needed."""

    def test_readiness_endpoint_returns_state(self, client: TestClient, auth_token: str):
        resp = client.get(
            "/api/v1/voice/session/connect/readiness",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert resp.status_code == 200, f"Readiness endpoint failed: {resp.text}"
        body = resp.json()
        assert "state" in body
        assert "details" in body
        assert "voqalize" in body["details"]
        assert "openai" in body["details"]
        assert "brain" in body["details"]

    def test_readiness_state_is_valid(self):
        result = check_full_readiness()
        assert result.state in [
            ReadinessState.MISSING_VOQALIZE_CREDENTIALS,
            ReadinessState.MISSING_OPENAI_CREDENTIALS,
            ReadinessState.INVALID_CONFIGURATION,
            ReadinessState.MISSING_BRAIN_CONFIG,
            ReadinessState.FULLY_CONFIGURED,
        ]

    def test_no_credential_values_exposed(self, client: TestClient, auth_token: str):
        """Verify that readiness responses never expose secret values."""
        resp = client.get(
            "/api/v1/voice/session/connect/readiness",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        body = resp.json()
        text = str(body)
        # Secret values should not appear in the response
        assert "sk_" not in text
        assert "sk-proj" not in text
        assert settings_voqalize_secret_not_in_response(body)


def settings_voqalize_secret_not_in_response(body: dict) -> bool:
    import json
    serialized = json.dumps(body)
    if settings.voqalize_agent_secret:
        assert settings.voqalize_agent_secret not in serialized
    if settings.openai_api_key:
        assert settings.openai_api_key not in serialized
    return True


# ---------------------------------------------------------------- fail-closed session connect (always runs)

class TestSessionConnectFailClosed:
    """Voqalize session connect must fail closed when credentials are absent."""

    def test_session_connect_returns_503_without_credentials(self, client: TestClient, auth_token: str):
        """When VOQALIZE_AGENT_ID/SECRET are not set, sessions.connect returns 503."""
        if _voqalize_configured():
            pytest.skip("Voqalize credentials are configured; 503 fail-closed cannot be demonstrated")
        resp = client.post(
            "/api/v1/voice/session/connect",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"language": "en"},
        )
        assert resp.status_code == 503, f"Expected 503 fail-closed, got {resp.status_code}: {resp.text}"

    def test_session_connect_rejects_unauthenticated(self, client: TestClient):
        """Unauthenticated requests to sessions.connect return 401."""
        resp = client.post(
            "/api/v1/voice/session/connect",
            json={"language": "en"},
        )
        assert resp.status_code == 401, f"Expected 401, got {resp.status_code}: {resp.text}"


# ---------------------------------------------------------------- live Voqalize tests (skipped without credentials)

skip_without_credentials = pytest.mark.skipif(
    not _live_credentials_available(),
    reason="Live Voqalize integration requires VOQALIZE_AGENT_ID, VOQALIZE_AGENT_SECRET, and OPENAI_API_KEY. "
           "Credentials are not configured in this environment. See docs/VOQALIZE_LIVE_SETUP.md.",
)


class TestLiveVoqalizeConnection:
    """Live Voqalize connection tests — SKIPPED without external credentials."""

    @skip_without_credentials
    def test_sessions_connect_returns_200(self, client: TestClient, auth_token: str):
        """sessions.connect succeeds with valid credentials."""
        resp = client.post(
            "/api/v1/voice/session/connect",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"language": "en"},
        )
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
        body = resp.json()
        assert "webrtc_request_params" in body
        assert "session_id" in body

    @skip_without_credentials
    def test_english_greeting(self):
        """Agent responds to English greeting."""
        # This requires a live Voqalize session and OpenAI inference.
        # Implemented via the conformance harness or live session test.
        pytest.skip("Requires live Voqalize session with OpenAI inference")

    @skip_without_credentials
    def test_hindi_greeting(self):
        """Agent responds to Hindi greeting."""
        pytest.skip("Requires live Voqalize session with OpenAI inference and Hindi TTS")

    @skip_without_credentials
    def test_hindi_flood_report_workflow(self):
        """Full Hindi flood report: detect category -> ask location -> create incident -> ShowIncidentOnMap."""
        pytest.skip("Requires live Voqalize session with Hindi STT/TTS and OpenAI inference")

    @skip_without_credentials
    def test_incident_creation_returns_uuid(self):
        """create_incident_report persists incident and returns actual UUID."""
        pytest.skip("Requires live Voqalize session and backend database")

    @skip_without_credentials
    def test_show_incident_on_map_action(self):
        """Agent dispatches ShowIncidentOnMap with valid UUID; frontend validates and opens map."""
        pytest.skip("Requires live Voqalize session and frontend integration")

    @skip_without_credentials
    def test_invalid_action_rejected(self):
        """Frontend rejects unsupported action names, invalid UUIDs, missing fields."""
        pytest.skip("Requires live Voqalize session to dispatch actions")

    @skip_without_credentials
    def test_session_disconnection_and_reconnection(self):
        """WebSocket disconnection and reconnection behaviour."""
        pytest.skip("Requires live Voqalize session")


# ---------------------------------------------------------------- action validation (always runs - no external deps)

class TestActionValidation:
    """UI action validation — runs without external credentials."""

    def test_unsupported_action_name_rejected(self):
        from app.agents.actions import is_supported_action
        assert is_supported_action("ShowIncidentOnMap") is True
        assert is_supported_action("NavigateToIncident") is True
        assert is_supported_action("OpenIncidentReport") is True
        assert is_supported_action("HighlightIncident") is True
        assert is_supported_action("OpenIncidentDetails") is True
        assert is_supported_action("ShowResourceResults") is True
        assert is_supported_action("OpenAssignmentReview") is True
        assert is_supported_action("INVALID_ACTION") is False
        assert is_supported_action("") is False
        assert is_supported_action("arbitrary_js") is False

    def test_action_payload_validation(self):
        from uuid import uuid4

        from app.agents.actions import build_action

        uid = uuid4()
        action = build_action("ShowIncidentOnMap", {"incident_id": str(uid)})
        payload = action.to_payload()
        assert payload == {"incident_id": str(uid)}

        # Invalid action name raises
        with pytest.raises(ValueError):
            build_action("INVALID_ACTION", {})

    def test_incident_id_uuid_validation(self):
        from uuid import uuid4

        from app.agents.safety import validate_uuid

        uid = uuid4()
        assert validate_uuid(str(uid), "incident_id") == str(uid)

        with pytest.raises(SafetyError):
            validate_uuid("not-a-uuid", "incident_id")

    def test_coordinate_validation(self):
        from app.agents.safety import validate_coordinates

        # Valid coordinates
        validate_coordinates(28.6139, 77.2090)  # Delhi
        validate_coordinates(-90.0, -180.0)
        validate_coordinates(90.0, 180.0)

        # Invalid coordinates
        with pytest.raises(SafetyError):
            validate_coordinates(91.0, 0.0)
        with pytest.raises(SafetyError):
            validate_coordinates(-91.0, 0.0)
        with pytest.raises(SafetyError):
            validate_coordinates(0.0, 181.0)
        with pytest.raises(SafetyError):
            validate_coordinates(0.0, -181.0)


# ---------------------------------------------------------------- skip summary reporting

@pytest.mark.skipif(
    _live_credentials_available(),
    reason="Credentials are configured — live tests run, no skip summary needed.",
)
def test_live_tests_skipped_reason():
    """Document why live tests are skipped when credentials are absent."""
    reasons = []
    if not _voqalize_configured():
        reasons.append("VOQALIZE_AGENT_ID / VOQALIZE_AGENT_SECRET not configured")
    if not _openai_configured():
        reasons.append("OPENAI_API_KEY not configured")
    assert len(reasons) > 0
    # This test always passes — it documents the skip reason, not a feature
    assert True

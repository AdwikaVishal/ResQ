"""Unit tests for RESQ Voqalize agent tools: argument validation,
identity handling, authorization, error handling."""
from uuid import uuid4

import pytest

from app.agents.actions import (
    NavigateToIncident,
    ShowIncidentOnMap,
    build_action,
    is_supported_action,
)
from app.agents.safety import SafetyError, emergency_advice, is_emergency, requires_confirmation
from app.agents.schemas import (
    CreateIncidentReportArgs,
    GetIncidentDetailsArgs,
    GetMissingIncidentInformationArgs,
    GetNearbyResourcesArgs,
    PrepareAssignmentArgs,
    SearchIncidentsArgs,
)

# ---------------------------------------------------------------- argument validation

def test_create_incident_report_args_valid():
    args = CreateIncidentReportArgs(
        category="FLOOD",
        description="Water in house",
        latitude=28.6139,
        longitude=77.2090,
        reported_urgency="HIGH",
        address="Delhi, India",
    )
    assert args.category == "FLOOD"
    assert args.latitude == 28.6139


def test_create_incident_report_args_invalid_category():
    with pytest.raises(ValueError):
        CreateIncidentReportArgs(
            category="INVALID",
            description="test",
            latitude=0.0,
            longitude=0.0,
        )


def test_create_incident_report_args_invalid_lat():
    with pytest.raises(ValueError):
        CreateIncidentReportArgs(
            category="FLOOD",
            description="test",
            latitude=91.0,
            longitude=0.0,
        )


def test_create_incident_report_args_invalid_lon():
    with pytest.raises(ValueError):
        CreateIncidentReportArgs(
            category="FLOOD",
            description="test",
            latitude=0.0,
            longitude=181.0,
        )


def test_search_incidents_args_defaults():
    args = SearchIncidentsArgs()
    assert args.limit == 20
    assert args.offset == 0
    assert args.category is None


def test_get_incident_details_args_valid():
    uid = uuid4()
    args = GetIncidentDetailsArgs(incident_id=uid)
    assert args.incident_id == uid


def test_get_missing_info_all_missing():
    args = GetMissingIncidentInformationArgs()
    assert args.category is None
    assert args.description is None
    assert args.has_location is False


def test_get_nearby_resources_args():
    args = GetNearbyResourcesArgs(latitude=28.6139, longitude=77.2090, radius_km=5.0)
    assert args.latitude == 28.6139
    assert args.radius_km == 5.0


def test_prepare_assignment_args_valid():
    args = PrepareAssignmentArgs(
        incident_id=uuid4(),
        responder_id=uuid4(),
    )
    assert args.resource_id is None


# ---------------------------------------------------------------- action validation

def test_is_supported_action():
    assert is_supported_action("ShowIncidentOnMap") is True
    assert is_supported_action("NavigateToIncident") is True
    assert is_supported_action("OpenIncidentReport") is True
    assert is_supported_action("HighlightIncident") is True
    assert is_supported_action("OpenIncidentDetails") is True
    assert is_supported_action("ShowResourceResults") is True
    assert is_supported_action("OpenAssignmentReview") is True
    assert is_supported_action("invalid_action") is False


def test_build_action_ShowIncidentOnMap():
    uid = uuid4()
    action = build_action("ShowIncidentOnMap", {"incident_id": str(uid)})
    assert isinstance(action, ShowIncidentOnMap)
    assert action.incident_id == str(uid)


def test_build_action_NavigateToIncident():
    uid = uuid4()
    action = build_action("NavigateToIncident", {"incident_id": str(uid)})
    assert isinstance(action, NavigateToIncident)
    assert action.incident_id == str(uid)


def test_build_action_unsupported():
    with pytest.raises(ValueError):
        build_action("invalid_action", {})


def test_action_to_payload():
    uid = uuid4()
    action = ShowIncidentOnMap(incident_id=str(uid))
    payload = action.to_payload()
    assert payload == {"incident_id": str(uid)}


# ---------------------------------------------------------------- safety

def test_is_emergency_en():
    assert is_emergency("building collapse", "en") is True
    assert is_emergency("fire", "en") is True
    assert is_emergency("flood in my area", "en") is False


def test_is_emergency_hi():
    assert is_emergency("आग लगी है", "hi") is True
    assert is_emergency("बाढ़ आ गई", "hi") is False


def test_emergency_advice():
    en = emergency_advice("en")
    hi = emergency_advice("hi")
    assert "emergency services" in en.lower()
    assert "आपातकालीन" in hi


def test_requires_confirmation():
    assert requires_confirmation("create_incident_report") is True
    assert requires_confirmation("prepare_assignment") is True
    assert requires_confirmation("search_incidents") is False
    assert requires_confirmation("get_dashboard_summary") is False


def test_safety_error():
    with pytest.raises(SafetyError):
        raise SafetyError("test error")

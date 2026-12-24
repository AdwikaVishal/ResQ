"""Integration tests for RESQ Voqalize agent tools against the real backend."""
from uuid import uuid4

import pytest

from app.agents.schemas import (
    CreateIncidentReportArgs,
    GetAvailableRespondersArgs,
    GetDashboardSummaryArgs,
    GetMissingIncidentInformationArgs,
    PrepareAssignmentArgs,
    SearchIncidentsArgs,
)
from app.agents.tools import (
    create_incident_report,
    get_available_responders,
    get_dashboard_summary,
    get_missing_incident_information,
    prepare_assignment,
    search_incidents,
)


class _FakeBrain:
    """Stand-in for the brain that provides session and dispatch capture."""

    def __init__(self, user_id, user_role="CITIZEN", language="en"):
        self.session = _FakeSession(user_id, user_role, language)
        self.dispatched = []


class _FakeSession:
    def __init__(self, user_id, user_role, language):
        self.init = {
            "user_id": str(user_id),
            "user_role": user_role,
            "language": language,
        }

    def dispatch(self, action):
        self.session_holder.dispatched.append(action)


# wire dispatch holder
_FakeSession.session_holder = None  # set per test


async def _make_brain(user_id, user_role="CITIZEN", language="en"):
    brain = _FakeBrain(user_id, user_role, language)
    brain.session.session_holder = brain
    return brain


@pytest.mark.asyncio
async def test_get_missing_info_all_missing(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await get_missing_incident_information(
        brain,
        GetMissingIncidentInformationArgs(),
    )
    assert "category" in result
    assert "description" in result
    assert "location" in result


@pytest.mark.asyncio
async def test_get_missing_info_complete(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await get_missing_incident_information(
        brain,
        GetMissingIncidentInformationArgs(
            category="FLOOD",
            description="water in house",
            has_location=True,
        ),
    )
    assert "all the required information" in result


@pytest.mark.asyncio
async def test_create_incident_report_unauthenticated(db):
    brain = await _make_brain(uuid4(), user_role="CITIZEN")
    result = await create_incident_report(
        brain,
        CreateIncidentReportArgs(
            category="FLOOD",
            description="test",
            latitude=0.0,
            longitude=0.0,
        ),
    )
    assert "session" in result.lower() or "identity" in result.lower()


@pytest.mark.asyncio
async def test_search_incidents_citizen_sees_own(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await search_incidents(
        brain,
        SearchIncidentsArgs(category="FLOOD", limit=10),
    )
    assert isinstance(result, str)


@pytest.mark.asyncio
async def test_get_dashboard_summary(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await get_dashboard_summary(brain, GetDashboardSummaryArgs())
    assert isinstance(result, str)


@pytest.mark.asyncio
async def test_prepare_assignment_requires_dispatcher(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await prepare_assignment(
        brain,
        PrepareAssignmentArgs(
            incident_id=uuid4(),
            responder_id=uuid4(),
        ),
    )
    assert "dispatcher" in result.lower() or "session" in result.lower()


@pytest.mark.asyncio
async def test_get_available_responders(db, citizen_user):
    brain = await _make_brain(citizen_user.id)
    result = await get_available_responders(
        brain,
        GetAvailableRespondersArgs(),
    )
    assert isinstance(result, str)

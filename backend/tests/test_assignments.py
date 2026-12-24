import uuid
from datetime import UTC

from geoalchemy2.shape import from_shape
from shapely.geometry import Point

from app.models import Incident, IncidentAssignment, IncidentStatus


def _make_incident(db, reporter_id, status=IncidentStatus.REPORTED):
    incident = Incident(
        title="Test incident",
        description="desc",
        category="FLOOD",
        severity="MEDIUM",
        status=status,
        verification_status="unverified",
        source="web",
        latitude=12.9716,
        longitude=77.5946,
        location=from_shape(Point(77.5946, 12.9716), srid=4326),
        address="Bengaluru",
        reporter_id=reporter_id,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


def _ensure_responder_profile(db, user):
    from app.models import Responder
    profile = db.query(Responder).filter(Responder.user_id == user.id).first()
    if not profile:
        profile = Responder(
            user_id=user.id,
            skills=["rescue", "first_aid"],
            availability="available",
            capacity=1,
        )
        db.add(profile)
        db.commit()
    return profile


def test_prepare_assignment_dispatcher(client, auth_headers, citizen_user, responder_user, db):
    incident = _make_incident(db, citizen_user.id)
    _ensure_responder_profile(db, responder_user)

    resp = client.post(
        "/api/v1/assignments/prepare",
        json={"incident_id": str(incident.id), "responder_id": str(responder_user.id)},
        headers=auth_headers,
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["status"] == "proposed"
    assert body["simulated"] is True
    assert body["responder_id"] == str(responder_user.id)
    assert body["incident_id"] == str(incident.id)
    assert "score" in body
    assert "reasons" in body


def test_prepare_assignment_citizen_forbidden(client, citizen_headers, citizen_user, responder_user, db):
    incident = _make_incident(db, citizen_user.id)

    resp = client.post(
        "/api/v1/assignments/prepare",
        json={"incident_id": str(incident.id), "responder_id": str(responder_user.id)},
        headers=citizen_headers,
    )
    assert resp.status_code == 403, resp.text


def test_approve_assignment(client, auth_headers, citizen_user, responder_user, db):
    incident = _make_incident(db, citizen_user.id)
    _ensure_responder_profile(db, responder_user)

    prep = client.post(
        "/api/v1/assignments/prepare",
        json={"incident_id": str(incident.id), "responder_id": str(responder_user.id)},
        headers=auth_headers,
    )
    assert prep.status_code == 201, prep.text
    assignment_id = prep.json()["id"]

    resp = client.post(
        f"/api/v1/assignments/{assignment_id}/approve",
        json={"approved": True},
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["status"] == "approved"
    assert body["approved_by"] is not None

    inc = db.get(Incident, incident.id)
    assert inc.status == IncidentStatus.ASSIGNED


def test_approve_already_approved_assignment(client, auth_headers, citizen_user, responder_user, db):
    from datetime import datetime

    incident = _make_incident(db, citizen_user.id)
    assignment = IncidentAssignment(
        incident_id=incident.id,
        responder_id=responder_user.id,
        assigned_by=citizen_user.id,
        status="approved",
        approved_at=datetime.now(UTC),
        approved_by=citizen_user.id,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    resp = client.post(
        f"/api/v1/assignments/{assignment.id}/approve",
        json={"approved": True},
        headers=auth_headers,
    )
    assert resp.status_code == 409, resp.text


def test_unauthorized_approval_citizen(client, citizen_headers, citizen_user, responder_user, db):

    incident = _make_incident(db, citizen_user.id)
    assignment = IncidentAssignment(
        incident_id=incident.id,
        responder_id=responder_user.id,
        assigned_by=citizen_user.id,
        status="proposed",
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    resp = client.post(
        f"/api/v1/assignments/{assignment.id}/approve",
        json={"approved": True},
        headers=citizen_headers,
    )
    assert resp.status_code == 403, resp.text


def test_approve_nonexistent_assignment(client, auth_headers):
    resp = client.post(
        f"/api/v1/assignments/{uuid.uuid4()}/approve",
        json={"approved": True},
        headers=auth_headers,
    )
    assert resp.status_code == 404, resp.text

from app.models import AuditLog, IncidentUpdate


def test_audit_log_created_on_patch(client, auth_headers, citizen_user, db):
    from geoalchemy2.shape import from_shape
    from shapely.geometry import Point

    from app.models import Incident

    incident = Incident(
        title="Audit test",
        description="desc",
        category="FLOOD",
        severity="MEDIUM",
        status="REPORTED",
        verification_status="unverified",
        source="web",
        latitude=12.9716,
        longitude=77.5946,
        location=from_shape(Point(77.5946, 12.9716), srid=4326),
        address="Bengaluru",
        reporter_id=citizen_user.id,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    before = db.query(AuditLog).count()

    resp = client.patch(
        f"/api/v1/incidents/{incident.id}",
        json={"severity": "HIGH", "status": "UNDER_REVIEW"},
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text

    after = db.query(AuditLog).count()
    assert after > before

    # an incident_update row should exist
    updates = db.query(IncidentUpdate).filter(IncidentUpdate.incident_id == incident.id).all()
    assert len(updates) >= 1


def test_verify_creates_incident_update(client, auth_headers, citizen_user, db):
    from geoalchemy2.shape import from_shape
    from shapely.geometry import Point

    from app.models import Incident, IncidentUpdate

    incident = Incident(
        title="Verify audit",
        description="desc",
        category="FLOOD",
        severity="MEDIUM",
        status="REPORTED",
        verification_status="unverified",
        source="web",
        latitude=12.9716,
        longitude=77.5946,
        location=from_shape(Point(77.5946, 12.9716), srid=4326),
        address="Bengaluru",
        reporter_id=citizen_user.id,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    resp = client.post(f"/api/v1/incidents/{incident.id}/verify", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["verification_status"] == "verified"

    updates = (
        db.query(IncidentUpdate)
        .filter(IncidentUpdate.incident_id == incident.id)
        .filter(IncidentUpdate.field_name == "verification_status")
        .all()
    )
    assert len(updates) >= 1

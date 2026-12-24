import uuid

from fastapi.testclient import TestClient


def _incident_payload(overrides=None) -> dict:
    payload = {
        "title": "Test flood incident",
        "description": "Waterlogging on test street.",
        "category": "FLOOD",
        "severity": "MEDIUM",
        "source": "web",
        "location": {"type": "Point", "coordinates": [77.5946, 12.9716]},
        "address": "Test Street, Bengaluru",
    }
    if overrides:
        payload.update(overrides)
    return payload


def test_create_incident(client: TestClient, citizen_headers: dict):
    resp = client.post("/api/v1/incidents", json=_incident_payload(), headers=citizen_headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["title"] == "Test flood incident"
    assert body["status"] == "REPORTED"
    assert body["verification_status"] == "unverified"
    assert body["location"]["type"] == "Point"
    assert len(body["location"]["coordinates"]) == 2
    assert "id" in body


def test_create_incident_invalid_coordinates(client: TestClient, citizen_headers: dict):
    resp = client.post(
        "/api/v1/incidents",
        json=_incident_payload({"location": {"type": "Point", "coordinates": [200.0, 100.0]}}),
        headers=citizen_headers,
    )
    assert resp.status_code == 400, resp.text


def test_create_incident_missing_fields(client: TestClient, citizen_headers: dict):
    resp = client.post("/api/v1/incidents", json={"title": "x"}, headers=citizen_headers)
    assert resp.status_code == 422, resp.text


def test_list_incidents_pagination(client: TestClient, citizen_headers: dict, db_session=None):
    # create several incidents
    for i in range(5):
        client.post(
            "/api/v1/incidents",
            json=_incident_payload({"title": f"Incident {i}"}),
            headers=citizen_headers,
        )
    resp = client.get("/api/v1/incidents?limit=2&offset=0", headers=citizen_headers)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert len(body["items"]) <= 2
    assert "total" in body
    assert "limit" in body
    assert "offset" in body


def test_list_incidents_filter_status(client: TestClient, citizen_headers: dict):
    client.post("/api/v1/incidents", json=_incident_payload({"status": "VERIFIED"}), headers=citizen_headers)
    resp = client.get("/api/v1/incidents?status=VERIFIED", headers=citizen_headers)
    assert resp.status_code == 200, resp.text
    for item in resp.json()["items"]:
        assert item["status"] == "VERIFIED"


def test_get_incident_by_id(client: TestClient, citizen_headers: dict):
    create = client.post("/api/v1/incidents", json=_incident_payload(), headers=citizen_headers)
    inc_id = create.json()["id"]
    resp = client.get(f"/api/v1/incidents/{inc_id}", headers=citizen_headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["id"] == inc_id


def test_get_incident_not_found(client: TestClient, citizen_headers: dict):
    resp = client.get(f"/api/v1/incidents/{uuid.uuid4()}", headers=citizen_headers)
    assert resp.status_code == 404, resp.text


def test_patch_incident_valid(client: TestClient, auth_headers: dict):
    create = client.post("/api/v1/incidents", json=_incident_payload(), headers=auth_headers)
    inc_id = create.json()["id"]
    resp = client.patch(
        f"/api/v1/incidents/{inc_id}",
        json={"status": "UNDER_REVIEW", "severity": "HIGH"},
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "UNDER_REVIEW"


def test_patch_incident_invalid_transition(client: TestClient, auth_headers: dict):
    create = client.post("/api/v1/incidents", json=_incident_payload(), headers=auth_headers)
    inc_id = create.json()["id"]
    # REPORTED -> IN_PROGRESS is not allowed
    resp = client.patch(
        f"/api/v1/incidents/{inc_id}",
        json={"status": "IN_PROGRESS"},
        headers=auth_headers,
    )
    assert resp.status_code == 409, resp.text


def test_triage_endpoint(client: TestClient, citizen_headers: dict):
    resp = client.post(
        "/api/v1/incidents/triage",
        json={
            "category": "FIRE",
            "description": "Building on fire, people trapped",
            "has_location": True,
            "reported_urgency": "critical",
            "corroboration_count": 3,
        },
        headers=citizen_headers,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["suggested_severity"] == "CRITICAL"
    assert body["human_review_required"] is True
    assert "reasons" in body
    assert "confidence" in body


def test_triage_missing_info(client: TestClient, citizen_headers: dict):
    resp = client.post(
        "/api/v1/incidents/triage",
        json={"category": "OTHER", "description": None, "has_location": False},
        headers=citizen_headers,
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert len(body["missing_information"]) > 0


def test_verify_incident_dispatcher(client: TestClient, auth_headers: dict):
    create = client.post("/api/v1/incidents", json=_incident_payload(), headers=auth_headers)
    inc_id = create.json()["id"]
    resp = client.post(f"/api/v1/incidents/{inc_id}/verify", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["verification_status"] == "verified"


def test_verify_incident_citizen_forbidden(client: TestClient, citizen_headers: dict):
    create = client.post("/api/v1/incidents", json=_incident_payload(), headers=citizen_headers)
    inc_id = create.json()["id"]
    resp = client.post(f"/api/v1/incidents/{inc_id}/verify", headers=citizen_headers)
    assert resp.status_code == 403, resp.text


def test_unauthenticated_rejected(client: TestClient):
    resp = client.post("/api/v1/incidents", json=_incident_payload())
    assert resp.status_code in (401, 403), resp.text

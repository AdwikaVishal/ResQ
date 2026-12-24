


def _resource_payload(overrides=None):
    payload = {
        "name": "Test Ambulance",
        "type": "ambulance",
        "address": "Test Depot, Bengaluru",
        "status": "available",
        "capacity": 2,
        "location": {"type": "Point", "coordinates": [77.5946, 12.9716]},
    }
    if overrides:
        payload.update(overrides)
    return payload


def test_create_resource_dispatcher(client, auth_headers):
    resp = client.post("/api/v1/resources", json=_resource_payload(), headers=auth_headers)
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["name"] == "Test Ambulance"
    assert body["type"] == "ambulance"


def test_create_resource_citizen_forbidden(client, citizen_headers):
    resp = client.post("/api/v1/resources", json=_resource_payload(), headers=citizen_headers)
    assert resp.status_code == 403, resp.text


def test_list_resources(client, auth_headers):
    client.post("/api/v1/resources", json=_resource_payload(), headers=auth_headers)
    resp = client.get("/api/v1/resources", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    assert len(resp.json()["items"]) >= 1


def test_spatial_resource_lookup(client, auth_headers, db):
    client.post("/api/v1/resources", json=_resource_payload(), headers=auth_headers)
    resp = client.get(
        "/api/v1/resources?lat=12.9716&lon=77.5946&radius_km=5",
        headers=auth_headers,
    )
    assert resp.status_code == 200, resp.text
    assert len(resp.json()["items"]) >= 1


def test_resource_filter_by_type(client, auth_headers):
    client.post("/api/v1/resources", json=_resource_payload({"type": "shelter"}), headers=auth_headers)
    resp = client.get("/api/v1/resources?type=shelter", headers=auth_headers)
    assert resp.status_code == 200, resp.text
    for item in resp.json()["items"]:
        assert item["type"] == "shelter"

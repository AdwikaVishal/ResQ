"""Authentication response-schema hardening tests.

Verifies login/register return the authenticated user object without
exposing password hashes, and that /me serializes the current user.
"""

from app.core.security import hash_password
from app.models import User, UserRole


def _auth_headers(user: User) -> dict[str, str]:
    from app.core.security import create_access_token

    token = create_access_token({"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}


def test_login_returns_token_and_user(client, db):
    user = User(
        email="login-tester@resq.local",
        password_hash=hash_password("password"),
        role=UserRole.CITIZEN,
        full_name="Login Tester",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "login-tester@resq.local", "password": "password"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body.get("token_type") == "bearer"
    assert "user" in body
    assert body["user"]["id"] == str(user.id)
    assert body["user"]["email"] == user.email
    assert "password_hash" not in body["user"]


def test_login_never_exposes_password_hash(client, db):
    user = User(
        email="nophash@resq.local",
        password_hash=hash_password("password"),
        role=UserRole.CITIZEN,
    )
    db.add(user)
    db.commit()

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "nophash@resq.local", "password": "password"},
    )
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert "password_hash" not in payload
    assert "password_hash" not in payload.get("user", {})


def test_register_never_exposes_password_hash(client, db):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "reg-nophash@resq.local",
            "password": "password123",
            "role": "CITIZEN",
            "full_name": "Reg Tester",
        },
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert "password_hash" not in body


def test_register_without_role_creates_citizen(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "default-citizen@resq.local", "password": "password123"},
    )
    assert resp.status_code == 201, resp.text
    assert resp.json()["role"] == "CITIZEN"


def test_register_rejects_dispatcher_role(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "public-dispatcher@resq.local", "password": "password123", "role": "DISPATCHER"},
    )
    assert resp.status_code == 422, resp.text


def test_register_rejects_responder_role(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "public-responder@resq.local", "password": "password123", "role": "RESPONDER"},
    )
    assert resp.status_code == 422, resp.text


def test_public_registration_does_not_change_existing_dispatcher_role(client, db):
    dispatcher = User(
        email="existing-dispatcher@resq.local",
        password_hash=hash_password("password123"),
        role=UserRole.DISPATCHER,
    )
    db.add(dispatcher)
    db.commit()

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": dispatcher.email,
            "password": "another-password",
            "role": "CITIZEN",
        },
    )
    db.refresh(dispatcher)
    assert response.status_code == 409
    assert dispatcher.role == UserRole.DISPATCHER


def test_me_returns_current_user(client, db):
    user = User(
        email="me-tester@resq.local",
        password_hash=hash_password("password"),
        role=UserRole.DISPATCHER,
        full_name="Me Tester",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    resp = client.get("/api/v1/auth/me", headers=_auth_headers(user))
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["id"] == str(user.id)
    assert body["email"] == user.email
    assert body["role"] == "DISPATCHER"
    assert "password_hash" not in body

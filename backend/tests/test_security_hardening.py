from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

import app.api.v1 as api
from app.core.config import settings
from app.core.security import hash_password
from app.main import create_app
from app.models import User, UserRole


def _login_user(db) -> User:
    user = User(
        email="cookie-user@resq.local",
        password_hash=hash_password("password123"),
        role=UserRole.CITIZEN,
    )
    db.add(user)
    db.commit()
    return user


def test_development_cookie_is_usable_over_local_http(client, db, monkeypatch):
    monkeypatch.setattr(settings, "app_env", "development")
    monkeypatch.setattr(settings, "auth_cookie_domain", None)
    monkeypatch.setattr(settings, "auth_cookie_path", "/")
    _login_user(db)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "cookie-user@resq.local", "password": "password123"},
    )
    cookie = response.headers["set-cookie"]
    assert response.status_code == 200
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie
    assert "Secure" not in cookie
    assert "Domain=" not in cookie


def test_production_cookie_is_secure_and_logout_clears_matching_attributes(
    client, db, monkeypatch
):
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "auth_cookie_domain", ".resq.example")
    monkeypatch.setattr(settings, "auth_cookie_path", "/api")
    _login_user(db)

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "cookie-user@resq.local", "password": "password123"},
    )
    cookie = login.headers["set-cookie"]
    assert login.status_code == 200
    assert "HttpOnly" in cookie
    assert "Secure" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/api" in cookie
    assert "Domain=.resq.example" in cookie

    logout = client.post("/api/v1/auth/logout")
    clear_cookie = logout.headers["set-cookie"]
    assert logout.status_code == 204
    assert "Max-Age=0" in clear_cookie
    assert "HttpOnly" in clear_cookie
    assert "Secure" in clear_cookie
    assert "SameSite=lax" in clear_cookie
    assert "Path=/api" in clear_cookie
    assert "Domain=.resq.example" in clear_cookie


def _production_app(monkeypatch, origins: str | None, hosts: str | None):
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "cors_origins", origins)
    monkeypatch.setattr(settings, "trusted_hosts", hosts)
    return create_app()


def test_production_requires_explicit_cors_origins_and_trusted_hosts(monkeypatch):
    with pytest.raises(RuntimeError, match="CORS_ORIGINS"):
        _production_app(monkeypatch, None, "api.resq.example")
    with pytest.raises(RuntimeError, match="TRUSTED_HOSTS"):
        _production_app(monkeypatch, "https://app.resq.example", None)


def test_production_rejects_wildcard_cors_with_credentials(monkeypatch):
    with pytest.raises(RuntimeError, match="wildcard"):
        _production_app(monkeypatch, "*", "api.resq.example")


def test_production_cors_allows_only_configured_origin(monkeypatch):
    app = _production_app(
        monkeypatch,
        "https://app.resq.example",
        "api.resq.example",
    )
    client = TestClient(app, base_url="http://api.resq.example")

    allowed = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://app.resq.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    denied = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://attacker.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed.headers.get("access-control-allow-origin") == "https://app.resq.example"
    assert "access-control-allow-origin" not in denied.headers


def test_production_rejects_untrusted_host(monkeypatch):
    app = _production_app(
        monkeypatch,
        "https://app.resq.example",
        "api.resq.example",
    )
    response = TestClient(app).get("/api/v1/health", headers={"host": "attacker.example"})
    assert response.status_code == 400


def test_database_readiness_returns_ready(monkeypatch):
    class Connection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def execute(self, statement):
            assert str(statement) == "SELECT 1"

    monkeypatch.setattr(api, "engine", SimpleNamespace(connect=Connection))
    response = TestClient(api_app()).get("/api/v1/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ready"}


def test_database_readiness_hides_database_error(monkeypatch):
    class BrokenEngine:
        def connect(self):
            raise SQLAlchemyError("credential-bearing internal database failure")

    monkeypatch.setattr(api, "engine", BrokenEngine())
    response = TestClient(api_app()).get("/api/v1/ready")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "HTTP_ERROR"
    assert "unavailable" in response.json()["error"]["message"]
    assert "credential-bearing" not in response.text


def api_app():
    # The API router is included in the application through main.create_app.
    return create_app()

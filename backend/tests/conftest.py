"""Pytest configuration for RESQ backend tests.

Uses a dedicated test database (resq_test). Schema is provisioned via Alembic
once per session; each test runs inside a transaction that is rolled back,
keeping tests isolated.
"""

import os

import pytest  # noqa: E402

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://resq:resq@/resq_test?host=/tmp")
os.environ.setdefault("SECRET_KEY", "test-secret-key-do-not-use-in-production")
os.environ.setdefault("APP_ENV", "test")

from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from alembic import command  # noqa: E402
from app.api.v1.deps import get_db  # noqa: E402
from app.core.config import escape_alembic_config_value  # noqa: E402
from app.core.security import create_access_token  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User, UserRole  # noqa: E402


def pytest_configure() -> None:
    """Provision the test database schema via Alembic before tests run."""
    cfg = Config("alembic.ini")
    cfg.set_main_option(
        "sqlalchemy.url", escape_alembic_config_value(os.environ["DATABASE_URL"])
    )
    command.upgrade(cfg, "head")


@pytest.fixture
def db() -> Session:
    """Yield a SQLAlchemy session inside a rolled-back transaction."""
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db: Session):
    """Yield a FastAPI TestClient that uses the test db session."""

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def dispatcher_user(db: Session) -> User:
    user = User(
        email="dispatcher@resq.local",
        password_hash="x",
        role=UserRole.DISPATCHER,
        full_name="Dispatcher",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def citizen_user(db: Session) -> User:
    user = User(
        email="citizen@resq.local",
        password_hash="x",
        role=UserRole.CITIZEN,
        full_name="Citizen",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def responder_user(db: Session) -> User:
    user = User(
        email="responder@resq.local",
        password_hash="x",
        role=UserRole.RESPONDER,
        full_name="Responder",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _auth_headers(user: User) -> dict[str, str]:
    token = create_access_token({"sub": str(user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers(dispatcher_user: User) -> dict[str, str]:
    return _auth_headers(dispatcher_user)


@pytest.fixture
def citizen_headers(citizen_user: User) -> dict[str, str]:
    return _auth_headers(citizen_user)

"""Database migration tests.

Verifies Alembic can provision the schema and that the resulting tables
match the SQLAlchemy models.
"""

import os

from alembic.config import Config
from sqlalchemy import inspect, text

from alembic import command
from app.db.session import engine


def _alembic_cfg() -> Config:
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
    return cfg


def test_migration_upgrade_head_applies_cleanly(db):
    """Running upgrade head against an already-migrated test DB is idempotent."""
    cfg = _alembic_cfg()
    command.upgrade(cfg, "head")


def test_tables_exist(db):
    inspector = inspect(engine)
    expected = {
        "users",
        "incidents",
        "resources",
        "responders",
        "incident_assignments",
        "incident_updates",
        "agent_sessions",
        "audit_logs",
    }
    actual = set(inspector.get_table_names())
    missing = expected - actual
    assert not missing, f"Missing tables: {missing}"


def test_incident_assignments_has_required_columns(db):
    inspector = inspect(engine)
    cols = {c["name"] for c in inspector.get_columns("incident_assignments")}
    required = {
        "id",
        "incident_id",
        "responder_id",
        "resource_id",
        "assigned_by",
        "status",
        "assigned_at",
        "approved_at",
        "approved_by",
    }
    missing = required - cols
    assert not missing, f"Missing columns on incident_assignments: {missing}"


def test_postgis_extension_available(db):
    result = db.execute(text("SELECT postgis_full_version()")).scalar()
    assert result is not None
    assert "POSTGIS" in result

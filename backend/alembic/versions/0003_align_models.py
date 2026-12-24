"""align incident_assignments and add indexes

Revision ID: 0003_align_models
Revises: 0002_extended_models
Create Date: 2025-12-22 00:00:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003_align_models"
down_revision: str | None = "0002_extended_models"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # --- missing columns on incident_assignments ---
    op.add_column(
        "incident_assignments",
        sa.Column("resource_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "incident_assignments",
        sa.Column("status", sa.String(length=50), nullable=False, server_default="proposed"),
    )
    op.add_column(
        "incident_assignments",
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "incident_assignments",
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_incident_assignments_resource",
        "incident_assignments",
        "resources",
        ["resource_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_incident_assignments_approved_by",
        "incident_assignments",
        "users",
        ["approved_by"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        "ix_incident_assignments_status",
        "incident_assignments",
        ["status"],
    )

    # --- indexes on incidents (status exists; add severity + created_at) ---
    op.create_index(op.f("ix_incidents_severity"), "incidents", ["severity"])
    op.create_index(op.f("ix_incidents_created_at"), "incidents", ["created_at"])


def downgrade() -> None:
    op.drop_index(op.f("ix_incidents_created_at"), table_name="incidents")
    op.drop_index(op.f("ix_incidents_severity"), table_name="incidents")
    op.drop_index("ix_incident_assignments_status", table_name="incident_assignments")
    op.drop_constraint("fk_incident_assignments_approved_by", "incident_assignments", type_="foreignkey")
    op.drop_constraint("fk_incident_assignments_resource", "incident_assignments", type_="foreignkey")
    op.drop_column("incident_assignments", "approved_by")
    op.drop_column("incident_assignments", "approved_at")
    op.drop_column("incident_assignments", "status")
    op.drop_column("incident_assignments", "resource_id")

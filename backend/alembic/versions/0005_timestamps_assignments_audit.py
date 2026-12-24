"""add timestamps to incident_assignments and audit_logs

Revision ID: 0005_assign_audit_ts
Revises: 0004_incident_updates_updated_at
Create Date: 2025-12-22 00:00:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0005_assign_audit_ts"
down_revision: str | None = "0004_incident_updates_updated_at"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "incident_assignments",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.add_column(
        "incident_assignments",
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.add_column(
        "audit_logs",
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("audit_logs", "updated_at")
    op.drop_column("incident_assignments", "updated_at")
    op.drop_column("incident_assignments", "created_at")

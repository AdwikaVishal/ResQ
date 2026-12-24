"""add updated_at to incident_updates

Revision ID: 0004_incident_updates_updated_at
Revises: 0003_align_models
Create Date: 2025-12-22 00:00:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004_incident_updates_updated_at"
down_revision: str | None = "0003_align_models"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "incident_updates",
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("incident_updates", "updated_at")

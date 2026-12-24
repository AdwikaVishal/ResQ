from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_db
from app.models import Incident, IncidentAssignment, Resource, User
from app.schemas import DashboardSummary

router = APIRouter(tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    base = select(Incident).where(Incident.deleted_at.is_(None))
    if current_user.role == "CITIZEN":
        base = base.where(Incident.reporter_id == current_user.id)

    total = db.execute(select(func.count()).select_from(base.subquery())).scalar() or 0

    def count_by(column):
        stmt = select(column, func.count()).where(Incident.deleted_at.is_(None)).group_by(column)
        if current_user.role == "CITIZEN":
            stmt = stmt.where(Incident.reporter_id == current_user.id)
        rows = db.execute(stmt).all()
        return {str(getattr(k, "value", k)): v for k, v in rows}

    by_status = count_by(Incident.status)
    by_severity = count_by(Incident.severity)
    by_category = count_by(Incident.category)

    unverified = db.execute(
        select(func.count()).select_from(base.where(Incident.verification_status != "verified").subquery())
    ).scalar() or 0

    proposed = db.execute(
        select(func.count()).select_from(
            select(IncidentAssignment).where(IncidentAssignment.status == "proposed").subquery()
        )
    ).scalar() or 0

    available_resources = db.execute(
        select(func.count()).select_from(
            select(Resource).where(Resource.status == "available", Resource.deleted_at.is_(None)).subquery()
        )
    ).scalar() or 0

    return DashboardSummary(
        total_incidents=total,
        by_status=by_status,
        by_severity=by_severity,
        by_category=by_category,
        unverified_count=unverified,
        proposed_assignments=proposed,
        available_resources=available_resources,
    )

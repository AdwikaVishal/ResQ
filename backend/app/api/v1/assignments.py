from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_db, require_role
from app.models import Incident, IncidentAssignment, Resource, User
from app.schemas import AssignmentApprove, AssignmentOut, AssignmentPrepare
from app.services.assignment import prepare_assignment

router = APIRouter(tags=["assignments"])


@router.post("/prepare", response_model=dict, status_code=status.HTTP_201_CREATED)
def prepare_assignment_endpoint(
    payload: AssignmentPrepare,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("DISPATCHER"))],
):
    incident = db.get(Incident, payload.incident_id)
    if not incident or incident.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    responder = db.get(User, payload.responder_id)
    if not responder or not responder.is_active or responder.role != "RESPONDER":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Responder not found")
    resource = None
    if payload.resource_id:
        resource = db.get(Resource, payload.resource_id)
        if not resource or resource.deleted_at:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")

    proposal = prepare_assignment(db, incident, responder, resource)

    # Persist as proposed assignment
    assignment = IncidentAssignment(
        incident_id=incident.id,
        responder_id=responder.id,
        resource_id=resource.id if resource else None,
        assigned_by=current_user.id,
        status="proposed",
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    proposal["id"] = str(assignment.id)
    proposal["assigned_by"] = str(assignment.assigned_by)
    proposal["assigned_at"] = assignment.assigned_at.isoformat()
    return proposal


@router.post("/{assignment_id}/approve", response_model=AssignmentOut)
def approve_assignment(
    assignment_id: str,
    payload: AssignmentApprove,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("DISPATCHER"))],
):
    assignment = db.get(IncidentAssignment, assignment_id)
    if not assignment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assignment not found")
    if assignment.status != "proposed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Assignment is {assignment.status}, cannot approve",
        )
    if not payload.approved:
        assignment.status = "declined"
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        return _to_out(assignment)
    assignment.status = "approved"
    assignment.approved_at = datetime.now(UTC)
    assignment.approved_by = current_user.id
    # Mark incident assigned
    incident = db.get(Incident, assignment.incident_id)
    if incident:
        incident.status = "ASSIGNED"
        incident.assigned_responder_id = assignment.responder_id
        db.add(incident)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return _to_out(assignment)


@router.get("", response_model=list[AssignmentOut])
def list_assignments(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    incident_id: str | None = Query(None),
):
    # Return all assignments regardless of status for listing
    stmt = select(IncidentAssignment)
    if incident_id:
        stmt = stmt.where(IncidentAssignment.incident_id == incident_id)
    db_rows = db.execute(stmt).scalars().all()
    return [_to_out(r) for r in db_rows]


def _to_out(a: IncidentAssignment) -> AssignmentOut:
    return AssignmentOut(
        id=a.id,
        incident_id=a.incident_id,
        responder_id=a.responder_id,
        resource_id=a.resource_id,
        assigned_by=a.assigned_by,
        status=a.status,
        assigned_at=a.assigned_at,
        approved_at=a.approved_at,
        approved_by=a.approved_by,
    )

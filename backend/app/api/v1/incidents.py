import json
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from geoalchemy2.functions import ST_AsGeoJSON
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_db, require_role
from app.models import (
    AuditLog,
    Incident,
    IncidentUpdate,
    User,
)
from app.schemas import (
    IncidentCreate,
    IncidentListOut,
    IncidentOut,
    IncidentUpdateOut,
    TriageRequest,
    TriageResponse,
)
from app.schemas import IncidentUpdate as IncidentUpdateSchema
from app.services.triage import triage_incident

router = APIRouter(tags=["incidents"])

ALLOWED_TRANSITIONS: dict[str, list[str]] = {
    "REPORTED": ["UNDER_REVIEW", "VERIFIED", "CLOSED"],
    "UNDER_REVIEW": ["VERIFIED", "REPORTED", "CLOSED"],
    "VERIFIED": ["ASSIGNED", "CLOSED"],
    "ASSIGNED": ["IN_PROGRESS", "CLOSED"],
    "IN_PROGRESS": ["RESOLVED", "CLOSED"],
    "RESOLVED": ["CLOSED"],
    "CLOSED": [],
}


def _incident_to_out(incident: Incident, location_geojson: dict[str, Any] | None) -> IncidentOut:
    return IncidentOut(
        id=incident.id,
        title=incident.title,
        description=incident.description,
        category=incident.category,
        severity=incident.severity,
        status=incident.status,
        verification_status=incident.verification_status,
        confidence_metadata=incident.confidence_metadata,
        source=incident.source,
        latitude=incident.latitude,
        longitude=incident.longitude,
        location=location_geojson or {"type": "Point", "coordinates": [0, 0]},
        address=incident.address,
        reporter_id=incident.reporter_id,
        assigned_responder_id=incident.assigned_responder_id,
        resolved_at=incident.resolved_at,
        closed_at=incident.closed_at,
        deleted_at=incident.deleted_at,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
    )


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
def create_incident(
    payload: IncidentCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    lon, lat = payload.location.coordinates
    if not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid coordinates")
    point = from_shape(Point(lon, lat), srid=4326)
    incident = Incident(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        severity=payload.severity,
        status="REPORTED",
        verification_status="unverified",
        source=payload.source or "web",
        latitude=lat,
        longitude=lon,
        location=point,
        address=payload.address,
        reporter_id=current_user.id,
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return _incident_to_out(incident, {"type": "Point", "coordinates": [lon, lat]})


@router.post("/triage", response_model=TriageResponse)
def triage_endpoint(
    payload: TriageRequest,
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Deterministic triage suggestion. Does not persist or assign authoritative severity."""
    result = triage_incident(
        category=payload.category,
        description=payload.description,
        has_location=payload.has_location,
        reported_urgency=payload.reported_urgency,
        corroboration_count=payload.corroboration_count,
    )
    return TriageResponse(**result)


@router.get("", response_model=IncidentListOut)
def list_incidents(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    status_filter: str | None = Query(None, alias="status"),
    severity: str | None = None,
    category: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    radius_km: float | None = None,
    sort_by: str = Query("created_at"),
    sort_dir: str = Query("desc"),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
):
    stmt = select(Incident, ST_AsGeoJSON(Incident.location).label("location_geojson")).where(
        Incident.deleted_at.is_(None)
    )
    # CITIZEN sees only own incidents
    if current_user.role == "CITIZEN":
        stmt = stmt.where(Incident.reporter_id == current_user.id)
    if status_filter:
        stmt = stmt.where(Incident.status == status_filter)
    if severity:
        stmt = stmt.where(Incident.severity == severity)
    if category:
        stmt = stmt.where(Incident.category == category)
    if lat is not None and lon is not None and radius_km is not None:
        from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
        stmt = stmt.where(ST_DWithin(Incident.location, point, radius_km * 1000.0))

    # Sorting
    sort_col = getattr(Incident, sort_by, Incident.created_at)
    if sort_dir == "asc":
        stmt = stmt.order_by(sort_col.asc())
    else:
        stmt = stmt.order_by(sort_col.desc())

    # Total count
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar() or 0

    stmt = stmt.limit(limit).offset(offset)
    rows = db.execute(stmt).all()
    items = [
        _incident_to_out(incident, json.loads(geo) if geo else None)
        for incident, geo in rows
    ]
    return IncidentListOut(items=items, total=total, limit=limit, offset=offset)


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(
    incident_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    incident = db.get(Incident, incident_id)
    if not incident or incident.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    if current_user.role == "CITIZEN" and incident.reporter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your incident")
    geo = db.execute(select(ST_AsGeoJSON(Incident.location)).where(Incident.id == incident_id)).scalar()
    location = json.loads(geo) if geo else None
    return _incident_to_out(incident, location)


@router.patch("/{incident_id}", response_model=IncidentOut)
def update_incident(
    incident_id: UUID,
    payload: IncidentUpdateSchema,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    incident = db.get(Incident, incident_id)
    if not incident or incident.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    if current_user.role == "CITIZEN" and incident.reporter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your incident")
    # CITIZEN can only edit limited fields
    if current_user.role == "CITIZEN":
        for field in ("status", "assigned_responder_id", "severity", "category"):
            if getattr(payload, field) is not None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Citizen cannot update {field}",
                )

    # Record changes for audit
    update_data = payload.model_dump(exclude_unset=True)

    # Status transition enforcement (validate before mutating)
    if "status" in update_data:
        new_status = update_data["status"]
        old_status = incident.status
        allowed = ALLOWED_TRANSITIONS.get(old_status, [])
        if new_status != old_status and new_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Invalid status transition {old_status} -> {new_status}",
            )

    changes = {}
    for field, new_val in update_data.items():
        old_val = getattr(incident, field)
        if old_val != new_val:
            changes[field] = {"old": str(old_val), "new": str(new_val)}
            setattr(incident, field, new_val)

    db.add(incident)
    if changes:
        db.add(
            IncidentUpdate(
                incident_id=incident.id,
                updated_by=current_user.id,
                field_name=", ".join(changes.keys()),
                new_value=changes,
                note="Incident updated via API",
            )
        )
        db.add(
            AuditLog(
                user_id=current_user.id,
                action="incident.update",
                entity_type="incident",
                entity_id=incident.id,
                old_values={k: v["old"] for k, v in changes.items()},
                new_values={k: v["new"] for k, v in changes.items()},
            )
        )
    db.commit()
    db.refresh(incident)
    geo = db.execute(select(ST_AsGeoJSON(Incident.location)).where(Incident.id == incident_id)).scalar()
    location = json.loads(geo) if geo else None
    return _incident_to_out(incident, location)


@router.post("/{incident_id}/verify", response_model=IncidentOut)
def verify_incident(
    incident_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("DISPATCHER"))],
):
    incident = db.get(Incident, incident_id)
    if not incident or incident.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    incident.verification_status = "verified"
    db.add(incident)
    db.add(
        IncidentUpdate(
            incident_id=incident.id,
            updated_by=current_user.id,
            field_name="verification_status",
            new_value={"verification_status": "verified"},
            note="Incident verified by dispatcher",
        )
    )
    db.commit()
    db.refresh(incident)
    geo = db.execute(select(ST_AsGeoJSON(Incident.location)).where(Incident.id == incident_id)).scalar()
    location = json.loads(geo) if geo else None
    return _incident_to_out(incident, location)


@router.post("/{incident_id}/updates", response_model=IncidentUpdateOut, status_code=status.HTTP_201_CREATED)
def add_incident_update(
    incident_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    field_name: str | None = None,
    note: str | None = None,
):
    incident = db.get(Incident, incident_id)
    if not incident or incident.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")
    record = IncidentUpdate(
        incident_id=incident.id,
        updated_by=current_user.id,
        field_name=field_name,
        note=note,
        new_value={"source": "manual_update"},
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

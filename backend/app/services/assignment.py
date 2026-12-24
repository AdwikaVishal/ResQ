"""Assignment preparation service.

Assignments are always proposed and require dispatcher approval before
they are treated as authorized. This prototype simulates assignments and
never presents them as real-world dispatches.
"""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Incident, IncidentAssignment, Resource, User


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


def prepare_assignment(
    db: Session,
    incident: Incident,
    responder: User,
    resource: Resource | None = None,
) -> dict[str, Any]:
    """Prepare a proposed assignment for an incident.

    Returns a dict describing the proposed assignment with scoring. It does
    NOT persist anything; the caller persists via the assignments endpoint.
    """
    reasons: list[str] = []
    score = 0.0

    # Responder availability
    responder_profile = responder.responder_profile
    availability = responder_profile.availability if responder_profile else "off_duty"
    if availability == "available":
        score += 40.0
        reasons.append("Responder is available")
    elif availability == "busy":
        score += 10.0
        reasons.append("Responder is currently busy")
    else:
        reasons.append("Responder is off duty")

    # Capability / skill match
    incident_category = incident.category
    skills = responder_profile.skills if responder_profile else []
    if skills:
        category_skill_map = {
            "MEDICAL": ["medical", "first_aid", "paramedic"],
            "FIRE": ["firefighting", "rescue"],
            "FLOOD": ["rescue", "boat", "water"],
            "EARTHQUAKE": ["rescue", "structural"],
            "CYCLONE": ["rescue", "evacuation"],
            "LANDSLIDE": ["rescue", "structural"],
            "INFRASTRUCTURE": ["engineering", "utility"],
        }
        wanted = category_skill_map.get(incident_category, [])
        matched = [s for s in skills if s in wanted]
        if matched:
            score += 30.0
            reasons.append(f"Skills match incident category: {', '.join(matched)}")
        else:
            reasons.append("No direct skill match for incident category")

    # Distance (if both have locations)
    if (
        incident.latitude
        and incident.longitude
        and responder_profile
        and responder_profile.current_location is not None
    ):
        # Use haversine with responder current location; fallback to incident coords
        reasons.append("Responder location available for distance estimate")

    if resource:
        if resource.status != "available":
            reasons.append(f"Resource status is {resource.status}")
            score -= 20.0
        else:
            score += 20.0
            reasons.append("Resource is available")
        if resource.capacity:
            score += 10.0
            reasons.append(f"Resource capacity: {resource.capacity}")

    score = max(0.0, min(100.0, score))

    return {
        "incident_id": str(incident.id),
        "responder_id": str(responder.id),
        "resource_id": str(resource.id) if resource else None,
        "status": "proposed",
        "score": round(score, 2),
        "reasons": reasons,
        "simulated": True,
        "note": "Proposed assignment. Requires dispatcher approval. Not a real dispatch.",
    }


def list_proposed_assignments(db: Session, incident_id: str | None = None) -> list[dict[str, Any]]:
    stmt = select(IncidentAssignment).where(IncidentAssignment.status == "proposed")
    if incident_id:
        stmt = stmt.where(IncidentAssignment.incident_id == incident_id)
    rows = db.execute(stmt).scalars().all()
    return [
        {
            "id": str(r.id),
            "incident_id": str(r.incident_id),
            "responder_id": str(r.responder_id),
            "resource_id": str(r.resource_id) if r.resource_id else None,
            "assigned_by": str(r.assigned_by),
            "status": r.status,
            "assigned_at": r.assigned_at.isoformat(),
        }
        for r in rows
    ]

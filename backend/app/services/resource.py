"""Resource coordination service.

Proximity search uses PostGIS. Resources are part of a registry and are
simulated; they are never presented as real-world dispatches.
"""

from typing import Any

from geoalchemy2.functions import ST_Distance, ST_DWithin
from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Resource


def build_point(lon: float, lat: float) -> Any:
    return from_shape(Point(lon, lat), srid=4326)


def search_resources_nearby(
    db: Session,
    lon: float,
    lat: float,
    radius_km: float,
    resource_type: str | None = None,
    status: str | None = "available",
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Find resources within radius_km of (lon, lat) using PostGIS."""
    point = build_point(lon, lat)
    radius_meters = radius_km * 1000.0

    stmt = select(Resource).where(Resource.deleted_at.is_(None))
    if resource_type:
        stmt = stmt.where(Resource.type == resource_type)
    if status:
        stmt = stmt.where(Resource.status == status)
    # PostGIS distance filter
    stmt = stmt.where(
        ST_DWithin(Resource.location, point, radius_meters)
    )
    # Order by distance
    stmt = stmt.order_by(ST_Distance(Resource.location, point)).limit(limit)

    rows = db.execute(stmt).scalars().all()
    return [_resource_to_dict(r, lon, lat) for r in rows]


def _resource_to_dict(resource: Resource, lon: float, lat: float) -> dict[str, Any]:

    distance_km = None
    if resource.location is not None:
        # GeoAlchemy returns location; approximate distance via haversine if we can
        # extract coords. For simplicity, return None unless we parse WKT.
        pass
    return {
        "id": str(resource.id),
        "name": resource.name,
        "type": resource.type,
        "address": resource.address,
        "status": resource.status,
        "capacity": resource.capacity,
        "distance_km": distance_km,
        "created_at": resource.created_at.isoformat() if resource.created_at else None,
        "updated_at": resource.updated_at.isoformat() if resource.updated_at else None,
    }

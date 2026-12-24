import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from geoalchemy2.functions import ST_AsGeoJSON, ST_DWithin, ST_MakePoint, ST_SetSRID
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_db, require_role
from app.models import Resource, User
from app.schemas import ResourceCreate, ResourceListOut, ResourceOut, ResourceUpdate

router = APIRouter(tags=["resources"])


def _resource_to_out(resource: Resource, location_geojson: dict[str, Any] | None) -> ResourceOut:
    return ResourceOut(
        id=resource.id,
        name=resource.name,
        type=resource.type,
        address=resource.address,
        status=resource.status,
        capacity=resource.capacity,
        location=location_geojson,
        latitude=None,
        longitude=None,
        created_at=resource.created_at,
        updated_at=resource.updated_at,
        deleted_at=resource.deleted_at,
    )


@router.get("", response_model=ResourceListOut)
def list_resources(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    resource_type: str | None = Query(None, alias="type"),
    status: str | None = None,
    lat: float | None = None,
    lon: float | None = None,
    radius_km: float | None = None,
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
):
    stmt = select(Resource, ST_AsGeoJSON(Resource.location).label("location_geojson")).where(
        Resource.deleted_at.is_(None)
    )
    if resource_type:
        stmt = stmt.where(Resource.type == resource_type)
    if status:
        stmt = stmt.where(Resource.status == status)
    if lat is not None and lon is not None and radius_km is not None:
        point = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
        stmt = stmt.where(ST_DWithin(Resource.location, point, radius_km * 1000.0))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = db.execute(count_stmt).scalar() or 0

    stmt = stmt.limit(limit).offset(offset)
    rows = db.execute(stmt).all()
    items = [
        _resource_to_out(resource, json.loads(geo) if geo else None)
        for resource, geo in rows
    ]
    return ResourceListOut(items=items, total=total, limit=limit, offset=offset)


@router.post("", response_model=ResourceOut, status_code=status.HTTP_201_CREATED)
def create_resource(
    payload: ResourceCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("DISPATCHER"))],
):
    location = None
    lon = lat = None
    if payload.location:
        lon, lat = payload.location.coordinates
        if not (-180 <= lon <= 180) or not (-90 <= lat <= 90):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid coordinates")
        from geoalchemy2.shape import from_shape
        from shapely.geometry import Point
        location = from_shape(Point(lon, lat), srid=4326)
    resource = Resource(
        name=payload.name,
        type=payload.type,
        address=payload.address,
        status=payload.status,
        capacity=payload.capacity,
        location=location,
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)
    geo = (
        db.execute(select(ST_AsGeoJSON(Resource.location)).where(Resource.id == resource.id)).scalar()
        if location is not None
        else None
    )
    location_geojson = json.loads(geo) if geo else None
    return _resource_to_out(resource, location_geojson)


@router.patch("/{resource_id}", response_model=ResourceOut)
def update_resource(
    resource_id: str,
    payload: ResourceUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(require_role("DISPATCHER"))],
):
    resource = db.get(Resource, resource_id)
    if not resource or resource.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resource not found")
    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(resource, field, val)
    db.add(resource)
    db.commit()
    db.refresh(resource)
    geo = db.execute(select(ST_AsGeoJSON(Resource.location)).where(Resource.id == resource.id)).scalar()
    location_geojson = json.loads(geo) if geo else None
    return _resource_to_out(resource, location_geojson)

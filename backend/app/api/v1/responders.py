from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user, get_db
from app.models import Responder, User
from app.schemas import ResponderOut

router = APIRouter(tags=["responders"])


@router.get("", response_model=list[ResponderOut])
def list_responders(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    is_active: bool | None = None,
    availability: str | None = Query(None, alias="availability"),
):
    stmt = select(Responder).join(User)
    if is_active is not None:
        stmt = stmt.where(Responder.is_active == is_active)
    if availability:
        stmt = stmt.where(Responder.availability == availability)
    rows = db.execute(stmt).scalars().all()
    return [_to_out(r) for r in rows]


def _to_out(r: Responder) -> ResponderOut:
    return ResponderOut(
        id=r.id,
        user_id=r.user_id,
        email=r.user.email,
        full_name=r.user.full_name,
        skills=r.skills or [],
        availability=r.availability,
        capacity=r.capacity,
        is_active=r.is_active,
        created_at=r.created_at,
        updated_at=r.updated_at,
    )

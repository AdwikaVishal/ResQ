from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, EmailStr
from uuid6 import UUID


class TimestampMixin(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    created_at: datetime
    updated_at: datetime


# ---------- Users ----------

class UserBase(BaseModel):
    email: EmailStr
    full_name: str | None = None
    phone: str | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    role: str = "CITIZEN"


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    is_active: bool | None = None


class UserOut(UserBase, TimestampMixin):
    id: UUID
    role: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None


# ---------- Incidents ----------

class Location(BaseModel):
    type: str = "Point"
    coordinates: list[float] = Field(min_length=2, max_length=2)


class IncidentBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None
    category: str
    severity: str = "UNKNOWN"
    address: str | None = None


class IncidentCreate(IncidentBase):
    location: Location


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    category: str | None = None
    severity: str | None = None
    status: str | None = None
    address: str | None = None
    assigned_responder_id: UUID | None = None


class IncidentOut(IncidentBase, TimestampMixin):
    id: UUID
    location: dict[str, Any]
    reporter_id: UUID
    assigned_responder_id: UUID | None = None
    status: str
    resolved_at: datetime | None = None
    closed_at: datetime | None = None


class IncidentListOut(BaseModel):
    items: list[IncidentOut]
    total: int
    limit: int
    offset: int


# ---------- Resources ----------

class ResourceBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    type: str = Field(min_length=1, max_length=100)
    address: str | None = None
    status: str = "available"
    capacity: int | None = None


class ResourceCreate(ResourceBase):
    location: Location | None = None


class ResourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    type: str | None = Field(default=None, min_length=1, max_length=100)
    address: str | None = None
    status: str | None = None
    capacity: int | None = None


class ResourceOut(ResourceBase, TimestampMixin):
    id: UUID
    location: dict[str, Any] | None = None


# ---------- Assignments ----------

class AssignmentCreate(BaseModel):
    responder_id: UUID


class AssignmentOut(BaseModel):
    id: UUID
    incident_id: UUID
    responder_id: UUID
    assigned_by: UUID
    assigned_at: datetime


# ---------- Errors ----------

class ErrorDetail(BaseModel):
    field: str | None = None
    issue: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []
    request_id: str | None = None
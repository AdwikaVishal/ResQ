from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class TimestampMixin(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    created_at: datetime
    updated_at: datetime


# ---------- Users ----------

class UserBase(BaseModel):
    email: str
    full_name: str | None = None
    phone: str | None = None


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    # Kept in the request schema for compatibility with existing clients, but
    # public registration cannot select a privileged role.
    role: Literal["CITIZEN"] = "CITIZEN"


class UserLogin(BaseModel):
    email: str
    password: str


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
    user: UserOut | None = None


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
    source: str = "web"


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
    source: str | None = None


class IncidentOut(IncidentBase, TimestampMixin):
    id: UUID
    location: dict[str, Any]
    latitude: float | None = None
    longitude: float | None = None
    reporter_id: UUID
    assigned_responder_id: UUID | None = None
    status: str
    verification_status: str
    confidence_metadata: dict[str, Any] | None = None
    resolved_at: datetime | None = None
    closed_at: datetime | None = None
    deleted_at: datetime | None = None


class IncidentListOut(BaseModel):
    items: list[IncidentOut]
    total: int
    limit: int
    offset: int


# ---------- Triage ----------

class TriageRequest(BaseModel):
    category: str
    description: str | None = None
    has_location: bool = False
    reported_urgency: str | None = None
    corroboration_count: int = 0


class TriageResponse(BaseModel):
    suggested_severity: str
    reasons: list[str]
    missing_information: list[str]
    confidence: float
    human_review_required: bool


# ---------- Incident update (audit) ----------

class IncidentUpdateOut(BaseModel):
    id: UUID
    incident_id: UUID
    updated_by: UUID
    field_name: str | None = None
    old_value: dict[str, Any] | None = None
    new_value: dict[str, Any] | None = None
    note: str | None = None
    created_at: datetime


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
    latitude: float | None = None
    longitude: float | None = None
    deleted_at: datetime | None = None


class ResourceListOut(BaseModel):
    items: list[ResourceOut]
    total: int
    limit: int
    offset: int


# ---------- Responders ----------

class ResponderBase(BaseModel):
    skills: list[str] | None = None
    availability: str = "off_duty"
    capacity: int | None = None


class ResponderCreate(ResponderBase):
    user_id: UUID


class ResponderUpdate(BaseModel):
    skills: list[str] | None = None
    availability: str | None = None
    capacity: int | None = None
    is_active: bool | None = None


class ResponderOut(ResponderBase, TimestampMixin):
    id: UUID
    user_id: UUID
    email: str
    full_name: str | None = None
    availability: str
    capacity: int | None = None
    is_active: bool


# ---------- Assignments ----------

class AssignmentCreate(BaseModel):
    responder_id: UUID
    resource_id: UUID | None = None


class AssignmentPrepare(BaseModel):
    incident_id: UUID
    responder_id: UUID
    resource_id: UUID | None = None


class AssignmentOut(BaseModel):
    id: UUID
    incident_id: UUID
    responder_id: UUID
    resource_id: UUID | None = None
    assigned_by: UUID
    status: str
    assigned_at: datetime
    approved_at: datetime | None = None
    approved_by: UUID | None = None


class AssignmentApprove(BaseModel):
    approved: bool


# ---------- Dashboard ----------

class DashboardSummary(BaseModel):
    total_incidents: int
    by_status: dict[str, int]
    by_severity: dict[str, int]
    by_category: dict[str, int]
    unverified_count: int
    proposed_assignments: int
    available_resources: int


# ---------- Errors ----------

class ErrorDetail(BaseModel):
    field: str | None = None
    issue: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []
    request_id: str | None = None

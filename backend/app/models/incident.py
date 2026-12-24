import enum
import uuid
from typing import Any

from geoalchemy2 import Geography
from sqlalchemy import JSON, DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class UserRole(str, enum.Enum):  # noqa: UP042
    CITIZEN = "CITIZEN"
    DISPATCHER = "DISPATCHER"
    RESPONDER = "RESPONDER"


class IncidentStatus(str, enum.Enum):  # noqa: UP042
    REPORTED = "REPORTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    VERIFIED = "VERIFIED"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class IncidentSeverity(str, enum.Enum):  # noqa: UP042
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"


class IncidentCategory(str, enum.Enum):  # noqa: UP042
    FLOOD = "FLOOD"
    FIRE = "FIRE"
    EARTHQUAKE = "EARTHQUAKE"
    LANDSLIDE = "LANDSLIDE"
    CYCLONE = "CYCLONE"
    MEDICAL = "MEDICAL"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    OTHER = "OTHER"


class VerificationStatus(str, enum.Enum):  # noqa: UP042
    UNVERIFIED = "unverified"
    PENDING = "pending"
    VERIFIED = "verified"
    DISPUTED = "disputed"


class IncidentSource(str, enum.Enum):  # noqa: UP042
    MOBILE_APP = "mobile_app"
    WEB = "web"
    VOQALIZE = "voqalize"
    SMS = "sms"
    CALL = "call"


class ResponderAvailability(str, enum.Enum):  # noqa: UP042
    AVAILABLE = "available"
    BUSY = "busy"
    OFF_DUTY = "off_duty"


class AgentSessionStatus(str, enum.Enum):  # noqa: UP042
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class AssignmentStatus(str, enum.Enum):  # noqa: UP042
    PROPOSED = "proposed"
    APPROVED = "approved"
    DECLINED = "declined"
    COMPLETED = "completed"


# ---------------------------------------------------------------------------
# Core tables
# ---------------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.CITIZEN)
    full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    incidents_reported: Mapped[list["Incident"]] = relationship(
        back_populates="reporter", foreign_keys="[Incident.reporter_id]"
    )
    incidents_assigned: Mapped[list["Incident"]] = relationship(
        back_populates="assigned_responder", foreign_keys="[Incident.assigned_responder_id]"
    )
    assignments: Mapped[list["IncidentAssignment"]] = relationship(
        back_populates="responder", foreign_keys="[IncidentAssignment.responder_id]"
    )
    incident_updates: Mapped[list["IncidentUpdate"]] = relationship(back_populates="updated_by_user")
    agent_sessions: Mapped[list["AgentSession"]] = relationship(back_populates="user")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="user")
    responder_profile: Mapped["Responder | None"] = relationship(
        back_populates="user", uselist=False, foreign_keys="[Responder.user_id]"
    )


class Incident(Base):
    __tablename__ = "incidents"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[IncidentCategory] = mapped_column(Enum(IncidentCategory), nullable=False)
    severity: Mapped[IncidentSeverity] = mapped_column(
        Enum(IncidentSeverity), nullable=False, default=IncidentSeverity.UNKNOWN
    )
    status: Mapped[IncidentStatus] = mapped_column(
        Enum(IncidentStatus), nullable=False, default=IncidentStatus.REPORTED
    )
    verification_status: Mapped[str] = mapped_column(String(50), nullable=False, default="unverified")
    confidence_metadata: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="web")
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    location: Mapped[Any] = mapped_column(Geography(geometry_type="Point", srid=4326), nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    assigned_responder_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    resolved_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    closed_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    reporter: Mapped["User"] = relationship(back_populates="incidents_reported", foreign_keys=[reporter_id])
    assigned_responder: Mapped["User | None"] = relationship(
        back_populates="incidents_assigned", foreign_keys=[assigned_responder_id]
    )
    updates: Mapped[list["IncidentUpdate"]] = relationship(back_populates="incident")
    assignments: Mapped[list["IncidentAssignment"]] = relationship(back_populates="incident")
    agent_sessions: Mapped[list["AgentSession"]] = relationship(back_populates="incident")


class IncidentUpdate(Base):
    __tablename__ = "incident_updates"

    incident_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    updated_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=False
    )
    field_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    old_value: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    new_value: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    incident: Mapped["Incident"] = relationship(back_populates="updates")
    updated_by_user: Mapped["User"] = relationship(back_populates="incident_updates")


class Resource(Base):
    __tablename__ = "resources"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[Any] = mapped_column(Geography(geometry_type="Point", srid=4326), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="available")
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    current_incident_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True
    )
    deleted_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    assignments: Mapped[list["IncidentAssignment"]] = relationship(back_populates="resource")


class Responder(Base):
    __tablename__ = "responders"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    skills: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    availability: Mapped[str] = mapped_column(String(50), nullable=False, default="off_duty")
    current_location: Mapped[Any] = mapped_column(Geography(geometry_type="Point", srid=4326), nullable=True)
    capacity: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    user: Mapped["User"] = relationship(back_populates="responder_profile")

class IncidentAssignment(Base):
    __tablename__ = "incident_assignments"

    incident_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    responder_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    resource_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("resources.id", ondelete="SET NULL"), nullable=True
    )
    assigned_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="proposed")
    assigned_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    approved_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    incident: Mapped["Incident"] = relationship(back_populates="assignments")
    responder: Mapped["User"] = relationship(back_populates="assignments", foreign_keys=[responder_id])
    resource: Mapped["Resource | None"] = relationship(back_populates="assignments")


class AgentSession(Base):
    __tablename__ = "agent_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    incident_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship(back_populates="agent_sessions")
    incident: Mapped["Incident | None"] = relationship(back_populates="agent_sessions")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    old_values: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    new_values: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)

    user: Mapped["User | None"] = relationship(back_populates="audit_logs")

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ---------------------------------------------------------------- context

class AuthenticatedUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    role: str
    full_name: str | None = None
    phone: str | None = None
    is_active: bool


class ScreenContext(BaseModel):
    current_route: str | None = None
    current_incident_id: UUID | None = None
    open_panels: list[str] = []


class AgentContext(BaseModel):
    user: AuthenticatedUser | None = None
    screen: ScreenContext = Field(default_factory=ScreenContext)
    preferred_language: str = "en"
    session_id: str = ""
    agent_id: str | None = None


# ---------------------------------------------------------------- tool arguments

class IncidentLocation(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    address: str | None = None


class CreateIncidentReportArgs(BaseModel):
    category: str
    description: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    reported_urgency: str = "UNKNOWN"
    address: str | None = None

    @field_validator("category")
    @classmethod
    def _valid_category(cls, v: str) -> str:
        allowed = {
            "FLOOD", "FIRE", "EARTHQUAKE", "LANDSLIDE",
            "CYCLONE", "MEDICAL", "INFRASTRUCTURE", "OTHER",
        }
        if v.upper() not in allowed:
            raise ValueError(f"Invalid category: {v}")
        return v.upper()

    @field_validator("reported_urgency")
    @classmethod
    def _valid_urgency(cls, v: str) -> str:
        allowed = {"LOW", "MEDIUM", "HIGH", "CRITICAL", "UNKNOWN"}
        if v.upper() not in allowed:
            raise ValueError(f"Invalid urgency: {v}")
        return v.upper()


class SearchIncidentsArgs(BaseModel):
    category: str | None = None
    severity: str | None = None
    status: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    radius_km: float | None = Field(default=None, gt=0)
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class GetIncidentDetailsArgs(BaseModel):
    incident_id: UUID


class GetMissingIncidentInformationArgs(BaseModel):
    category: str | None = None
    description: str | None = None
    has_location: bool = False


class GetNearbyResourcesArgs(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_km: float = Field(default=10.0, gt=0)
    resource_type: str | None = None
    status: str | None = None
    limit: int = Field(default=20, ge=1, le=100)


class GetAvailableRespondersArgs(BaseModel):
    is_active: bool | None = None
    availability: str | None = None


class PrepareAssignmentArgs(BaseModel):
    incident_id: UUID
    responder_id: UUID
    resource_id: UUID | None = None


class GetDashboardSummaryArgs(BaseModel):
    pass


# ---------------------------------------------------------------- tool results

class ToolResult(BaseModel):
    ok: bool
    data: dict[str, Any] | None = None
    error: str | None = None
    error_code: str | None = None


class IncidentReportResult(ToolResult):
    incident_id: UUID | None = None
    status: str | None = None
    category: str | None = None
    severity: str | None = None


class IncidentSearchResult(ToolResult):
    incidents: list[dict[str, Any]] = []
    total: int = 0


class IncidentDetailsResult(ToolResult):
    incident: dict[str, Any] | None = None


class MissingInformationResult(ToolResult):
    missing: list[str] = []
    complete: bool = False


class NearbyResourcesResult(ToolResult):
    resources: list[dict[str, Any]] = []
    total: int = 0


class AvailableRespondersResult(ToolResult):
    responders: list[dict[str, Any]] = []
    total: int = 0


class AssignmentPrepareResult(ToolResult):
    assignment_id: UUID | None = None
    status: str | None = None
    score: float | None = None
    reasons: list[str] = []
    simulated: bool = False


class DashboardSummaryResult(ToolResult):
    summary: dict[str, Any] | None = None


# ---------------------------------------------------------------- action payloads

class NavigateToIncidentPayload(BaseModel):
    incident_id: UUID


class OpenIncidentReportPayload(BaseModel):
    category: str | None = None
    description: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class ShowIncidentOnMapPayload(BaseModel):
    incident_id: UUID


class HighlightIncidentPayload(BaseModel):
    incident_id: UUID


class OpenIncidentDetailsPayload(BaseModel):
    incident_id: UUID


class ShowResourceResultsPayload(BaseModel):
    resources: list[dict[str, Any]]
    incident_id: UUID | None = None


class OpenAssignmentReviewPayload(BaseModel):
    assignment_id: UUID
    incident_id: UUID
    responder_id: UUID
    resource_id: UUID | None = None
    score: float | None = None
    reasons: list[str] = []


# ---------------------------------------------------------------- language

SUPPORTED_LANGUAGES = {"en": "English", "hi": "Hindi"}

LANGUAGE_ALIASES = {
    "en": "en",
    "english": "en",
    "hi": "hi",
    "hindi": "hi",
    "हिन्दी": "hi",
    "हिंदी": "hi",
}

DEFAULT_LANGUAGE = "en"
EMERGENCY_LANGUAGE = "en"

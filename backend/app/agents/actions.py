from typing import Any

from voqalize.sdk import Action

# ---------------------------------------------------------------- typed actions
# Wire names are pinned to PascalCase to match the existing frontend
# AgentActionHandler contract (agentActionTypes.ts). The Voqalize SDK
# converts class names to snake_case by default; name= overrides that.

class NavigateToIncident(Action, name="NavigateToIncident"):
    incident_id: str


class OpenIncidentReport(Action, name="OpenIncidentReport"):
    category: str | None = None
    description: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class ShowIncidentOnMap(Action, name="ShowIncidentOnMap"):
    incident_id: str


class HighlightIncident(Action, name="HighlightIncident"):
    incident_id: str


class OpenIncidentDetails(Action, name="OpenIncidentDetails"):
    incident_id: str


class ShowResourceResults(Action, name="ShowResourceResults"):
    resources: list[dict[str, Any]] = []
    incident_id: str | None = None


class OpenAssignmentReview(Action, name="OpenAssignmentReview"):
    assignment_id: str
    incident_id: str
    responder_id: str
    resource_id: str | None = None
    score: float | None = None
    reasons: list[str] = []


# ---------------------------------------------------------------- dispatch helpers

ACTION_REGISTRY: dict[str, type[Action]] = {
    "NavigateToIncident": NavigateToIncident,
    "OpenIncidentReport": OpenIncidentReport,
    "ShowIncidentOnMap": ShowIncidentOnMap,
    "HighlightIncident": HighlightIncident,
    "OpenIncidentDetails": OpenIncidentDetails,
    "ShowResourceResults": ShowResourceResults,
    "OpenAssignmentReview": OpenAssignmentReview,
}


SUPPORTED_ACTION_NAMES = frozenset(ACTION_REGISTRY.keys())


def is_supported_action(name: str) -> bool:
    return name in SUPPORTED_ACTION_NAMES


def build_action(name: str, payload: dict[str, Any]) -> Action:
    if not is_supported_action(name):
        raise ValueError(f"Unsupported action name: {name}")
    cls = ACTION_REGISTRY[name]
    return cls(**payload)

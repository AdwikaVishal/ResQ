export type AgentActionType =
  | "NavigateToIncident"
  | "OpenIncidentReport"
  | "ShowIncidentOnMap"
  | "HighlightIncident"
  | "OpenIncidentDetails"
  | "ShowResourceResults"
  | "OpenAssignmentReview"

export interface AgentActionPayload {
  NavigateToIncident: { incident_id: string }
  OpenIncidentReport: {}
  ShowIncidentOnMap: { incident_id: string }
  HighlightIncident: { incident_id: string }
  OpenIncidentDetails: { incident_id: string }
  ShowResourceResults: {
    query?: string
    lat?: number
    lon?: number
    radius_km?: number
  }
  OpenAssignmentReview: {}
}

export interface AgentAction<T extends AgentActionType = AgentActionType> {
  type: T
  payload: AgentActionPayload[T]
  ts: string
  request_id: string
}

export type AgentEffectKind =
  | "navigate"
  | "selectIncident"
  | "highlightIncident"
  | "showResources"
  | "openReport"
  | "toast"
  | "none"

export interface AgentEffect {
  kind: AgentEffectKind
  payload?: unknown
}

export interface AgentActionContext {
  navigate: (to: string) => void
  onSelectIncident: (incidentId: string) => void
  onHighlightIncident: (incidentId: string) => void
  onShowResources: (params?: { lat?: number; lon?: number; radius_km?: number; query?: string }) => void
  onOpenReport: () => void
  toast: (message: string) => void
}

export function isAgentAction(action: unknown): action is AgentAction {
  if (!action || typeof action !== "object") return false
  const a = action as Record<string, unknown>
  if (typeof a.type !== "string") return false
  if (typeof a.ts !== "string") return false
  if (typeof a.request_id !== "string") return false
  if (!a.payload || typeof a.payload !== "object") return false
  const validTypes: string[] = [
    "NavigateToIncident",
    "OpenIncidentReport",
    "ShowIncidentOnMap",
    "HighlightIncident",
    "OpenIncidentDetails",
    "ShowResourceResults",
    "OpenAssignmentReview",
  ]
  return validTypes.includes(a.type as string)
}

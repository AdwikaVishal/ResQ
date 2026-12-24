import type {
  GeoJSONPoint,
  IncidentCategory,
  IncidentCreateInput,
  IncidentSeverity,
} from "./index"

export interface VoqalizeActionPayload {
  NAVIGATE_TO_INCIDENT: { incident_id: string }
  OPEN_INCIDENT_REPORT: {
    category?: string
    description?: string
    latitude?: number
    longitude?: number
  }
  SHOW_INCIDENT_ON_MAP: { incident_id: string }
  HIGHLIGHT_INCIDENT: { incident_id: string }
  OPEN_INCIDENT_DETAILS: { incident_id: string }
  SHOW_RESOURCE_RESULTS: {
    resources: Array<Record<string, unknown>>
    incident_id?: string
  }
  OPEN_ASSIGNMENT_REVIEW: {
    assignment_id: string
    incident_id: string
    responder_id: string
    resource_id?: string | null
    score?: number | null
    reasons: string[]
  }
  VOQALIZE_ACK: { message: string }
  VOQALIZE_REQUEST_FIELD: {
    field: "title" | "description" | "category" | "severity" | "location"
    prompt: string
  }
  VOQALIZE_CONFIRM_INCIDENT: { incident: Partial<IncidentCreateInput> }
  VOQALIZE_SUBMIT_INCIDENT: { incident: IncidentCreateInput }
  VOQALIZE_SET_SEVERITY: { severity: IncidentSeverity }
  VOQALIZE_SET_CATEGORY: { category: IncidentCategory }
  VOQALIZE_SET_LOCATION: { location: GeoJSONPoint }
  VOQALIZE_ERROR: { code: string; message: string; retryable: boolean }
  VOQALIZE_HELP: { topics: string[] }
}

export type VoqalizeActionType = keyof VoqalizeActionPayload

export interface VoqalizeAction<T extends VoqalizeActionType = VoqalizeActionType> {
  type: T
  payload: VoqalizeActionPayload[T]
  ts: string
  request_id: string
}

export type VoqalizeHandler<T extends VoqalizeActionType> = (
  payload: VoqalizeActionPayload[T],
  draft: import("./index").IncidentDraft,
) => { draft: import("./index").IncidentDraft; effects: VoqalizeEffect[] }

export interface VoqalizeEffect {
  kind: "toast" | "navigate" | "map" | "none"
  payload?: unknown
}

export const SUPPORTED_ACTION_TYPES: VoqalizeActionType[] = [
  "NAVIGATE_TO_INCIDENT",
  "OPEN_INCIDENT_REPORT",
  "SHOW_INCIDENT_ON_MAP",
  "HIGHLIGHT_INCIDENT",
  "OPEN_INCIDENT_DETAILS",
  "SHOW_RESOURCE_RESULTS",
  "OPEN_ASSIGNMENT_REVIEW",
  "VOQALIZE_ACK",
  "VOQALIZE_REQUEST_FIELD",
  "VOQALIZE_CONFIRM_INCIDENT",
  "VOQALIZE_SUBMIT_INCIDENT",
  "VOQALIZE_SET_SEVERITY",
  "VOQALIZE_SET_CATEGORY",
  "VOQALIZE_SET_LOCATION",
  "VOQALIZE_ERROR",
  "VOQALIZE_HELP",
]

export function isSupportedActionType(type: string): type is VoqalizeActionType {
  return SUPPORTED_ACTION_TYPES.includes(type as VoqalizeActionType)
}

export function isValidUuid(value: unknown): value is string {
  if (typeof value !== "string") return false
  const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
  return uuidRegex.test(value)
}

export function isValidCoordinates(lat: unknown, lon: unknown): boolean {
  if (typeof lat !== "number" || typeof lon !== "number") return false
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) return false
  return lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180
}

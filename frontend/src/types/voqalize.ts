import type {
  GeoJSONPoint,
  IncidentCategory,
  IncidentCreateInput,
  IncidentDraft,
  IncidentSeverity,
} from "./index"

export interface VoqalizeActionPayload {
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
  draft: IncidentDraft,
) => { draft: IncidentDraft; effects: VoqalizeEffect[] }

export interface VoqalizeEffect {
  kind: "toast" | "navigate" | "map" | "none"
  payload?: unknown
}
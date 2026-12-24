export type IncidentStatus =
  | "REPORTED"
  | "UNDER_REVIEW"
  | "VERIFIED"
  | "ASSIGNED"
  | "IN_PROGRESS"
  | "RESOLVED"
  | "CLOSED"

export type IncidentSeverity = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL" | "UNKNOWN"

export type IncidentCategory =
  | "FLOOD"
  | "FIRE"
  | "EARTHQUAKE"
  | "LANDSLIDE"
  | "CYCLONE"
  | "MEDICAL"
  | "INFRASTRUCTURE"
  | "OTHER"

export type UserRole = "CITIZEN" | "DISPATCHER" | "RESPONDER"

export interface GeoJSONPoint {
  type: "Point"
  coordinates: [number, number]
}

export interface User {
  id: string
  email: string
  role: UserRole
  full_name?: string | null
  phone?: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Incident {
  id: string
  title: string
  description?: string | null
  category: IncidentCategory
  severity: IncidentSeverity
  status: IncidentStatus
  verification_status: string
  location: GeoJSONPoint
  address?: string | null
  reporter_id: string
  assigned_responder_id?: string | null
  resolved_at?: string | null
  closed_at?: string | null
  created_at: string
  updated_at: string
  latitude?: number | null
  longitude?: number | null
  confidence_metadata?: Record<string, unknown> | null
}

export interface IncidentCreateInput {
  title: string
  description?: string
  category: IncidentCategory
  severity?: IncidentSeverity
  location: GeoJSONPoint
  address?: string
  source?: string
}

export interface IncidentUpdateInput {
  title?: string
  description?: string | null
  category?: IncidentCategory
  severity?: IncidentSeverity
  status?: IncidentStatus
  address?: string | null
  assigned_responder_id?: string | null
}

export interface Resource {
  id: string
  name: string
  type: string
  address?: string | null
  location: GeoJSONPoint | null
  status: string
  capacity?: number | null
  created_at: string
  updated_at: string
  deleted_at?: string | null
  latitude?: number | null
  longitude?: number | null
}

export interface ResourceCreateInput {
  name: string
  type: string
  address?: string
  status?: string
  capacity?: number
  location?: GeoJSONPoint | null
}

export interface ResourceUpdateInput {
  name?: string
  type?: string
  address?: string | null
  status?: string
  capacity?: number | null
}

export interface Responder {
  id: string
  user_id: string
  email: string
  full_name?: string | null
  skills: string[]
  availability: string
  capacity?: number | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Assignment {
  id: string
  incident_id: string
  responder_id: string
  resource_id?: string | null
  assigned_by: string
  status: string
  assigned_at: string
  approved_at?: string | null
  approved_by?: string | null
}

export interface AssignmentPrepareInput {
  incident_id: string
  responder_id: string
  resource_id?: string | null
}

export interface AssignmentApproveInput {
  approved: boolean
}

export interface IncidentUpdateRecord {
  id: string
  incident_id: string
  updated_by: string
  field_name?: string | null
  old_value?: Record<string, unknown> | null
  new_value?: Record<string, unknown> | null
  note?: string | null
  created_at: string
}

export interface TriageRequestInput {
  category: string
  description?: string | null
  has_location: boolean
  reported_urgency?: string | null
  corroboration_count?: number
}

export interface TriageResponse {
  suggested_severity: string
  reasons: string[]
  missing_information: string[]
  confidence: number
  human_review_required: boolean
}

export interface DashboardSummary {
  total_incidents: number
  by_status: Record<string, number>
  by_severity: Record<string, number>
  by_category: Record<string, number>
  unverified_count: number
  proposed_assignments: number
  available_resources: number
}

export interface Paginated<T> {
  items: T[]
  total: number
  limit: number
  offset: number
}

export interface IncidentDraft {
  title: string
  description: string
  category: IncidentCategory | null
  severity: IncidentSeverity | null
  location: GeoJSONPoint | null
  address: string
}

export interface ApiError {
  code: string
  message: string
  details: Array<{ field?: string; issue: string }>
  request_id?: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface LoginInput {
  email: string
  password: string
}

export interface RegisterInput {
  email: string
  password: string
  role?: UserRole
  full_name?: string
  phone?: string
}

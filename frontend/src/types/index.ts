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
  location: GeoJSONPoint
  address?: string | null
  reporter_id: string
  assigned_responder_id?: string | null
  resolved_at?: string | null
  closed_at?: string | null
  created_at: string
  updated_at: string
}

export interface IncidentCreateInput {
  title: string
  description?: string
  category: IncidentCategory
  severity?: IncidentSeverity
  location: GeoJSONPoint
  address?: string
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
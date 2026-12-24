import type {
  Assignment,
  AssignmentApproveInput,
  AssignmentPrepareInput,
  AuthTokens,
  DashboardSummary,
  Incident,
  IncidentCreateInput,
  IncidentUpdateInput,
  IncidentUpdateRecord,
  LoginInput,
  Paginated,
  RegisterInput,
  Resource,
  ResourceCreateInput,
  ResourceUpdateInput,
  Responder,
  TriageRequestInput,
  TriageResponse,
  User,
} from "@/types"

const API_BASE =
  (import.meta as { env: { VITE_API_BASE?: string } }).env.VITE_API_BASE || "/api/v1"

const TOKEN_KEY = "resq_token"

export function getToken(): string | null {
  if (typeof window === "undefined") return null
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null): void {
  if (typeof window === "undefined") return
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

class ApiError extends Error {
  constructor(public status: number, public error: ApiErrorBody, message: string) {
    super(message)
    this.name = "ApiError"
  }
}

export interface ApiErrorBody {
  code: string
  message: string
  details: Array<{ field?: string; issue: string }>
  request_id?: string
}

async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const token = getToken()
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string>),
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers })
  let body: any = null
  const ct = res.headers.get("content-type") || ""
  if (ct.includes("application/json")) body = await res.json()
  else body = await res.text()

  if (!res.ok) {
    const err: ApiErrorBody =
      body && body.error ? body.error : { code: String(res.status), message: body || res.statusText, details: [], request_id: undefined }
    throw new ApiError(res.status, err, err.message)
  }
  return body as T
}

export const api = {
  // Auth
  register: (input: RegisterInput) =>
    request<User>("/auth/register", { method: "POST", body: JSON.stringify(input) }),
  login: (input: LoginInput) =>
    request<AuthTokens & { user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify(input),
    }),
  logout: () => request<void>("/auth/logout", { method: "POST" }),
  me: () => request<User>("/auth/me"),

  // Incidents
  getIncidents: (params?: {
    status?: string
    severity?: string
    category?: string
    lat?: number
    lon?: number
    radius_km?: number
    sort_by?: string
    sort_dir?: string
    limit?: number
    offset?: number
  }) => {
    const search = new URLSearchParams()
    if (params?.status) search.set("status", params.status)
    if (params?.severity) search.set("severity", params.severity)
    if (params?.category) search.set("category", params.category)
    if (params?.lat !== undefined) search.set("lat", String(params.lat))
    if (params?.lon !== undefined) search.set("lon", String(params.lon))
    if (params?.radius_km !== undefined) search.set("radius_km", String(params.radius_km))
    if (params?.sort_by) search.set("sort_by", params.sort_by)
    if (params?.sort_dir) search.set("sort_dir", params.sort_dir)
    if (params?.limit !== undefined) search.set("limit", String(params.limit))
    if (params?.offset !== undefined) search.set("offset", String(params.offset))
    const qs = search.toString()
    return request<Paginated<Incident>>(`/incidents${qs ? `?${qs}` : ""}`, {
      method: "GET",
    })
  },
  getIncident: (id: string) => request<Incident>(`/incidents/${id}`),
  createIncident: (input: IncidentCreateInput) =>
    request<Incident>("/incidents", { method: "POST", body: JSON.stringify(input) }),
  updateIncident: (id: string, patch: IncidentUpdateInput) =>
    request<Incident>(`/incidents/${id}`, { method: "PATCH", body: JSON.stringify(patch) }),
  verifyIncident: (id: string) =>
    request<Incident>(`/incidents/${id}/verify`, { method: "POST" }),
  addIncidentUpdate: (id: string, field_name?: string, note?: string) => {
    const search = new URLSearchParams()
    if (field_name) search.set("field_name", field_name)
    if (note) search.set("note", note)
    const qs = search.toString()
    return request<IncidentUpdateRecord>(`/incidents/${id}/updates${qs ? `?${qs}` : ""}`, {
      method: "POST",
    })
  },
  triage: (input: TriageRequestInput) =>
    request<TriageResponse>("/incidents/triage", { method: "POST", body: JSON.stringify(input) }),

  // Dashboard
  getDashboardSummary: () => request<DashboardSummary>("/dashboard/summary"),

  // Resources
  getResources: (params?: {
    type?: string
    status?: string
    lat?: number
    lon?: number
    radius_km?: number
    limit?: number
    offset?: number
  }) => {
    const search = new URLSearchParams()
    if (params?.type) search.set("type", params.type)
    if (params?.status) search.set("status", params.status)
    if (params?.lat !== undefined) search.set("lat", String(params.lat))
    if (params?.lon !== undefined) search.set("lon", String(params.lon))
    if (params?.radius_km !== undefined) search.set("radius_km", String(params.radius_km))
    if (params?.limit !== undefined) search.set("limit", String(params.limit))
    if (params?.offset !== undefined) search.set("offset", String(params.offset))
    const qs = search.toString()
    return request<Paginated<Resource>>(`/resources${qs ? `?${qs}` : ""}`, { method: "GET" })
  },
  createResource: (input: ResourceCreateInput) =>
    request<Resource>("/resources", { method: "POST", body: JSON.stringify(input) }),
  updateResource: (id: string, patch: ResourceUpdateInput) =>
    request<Resource>(`/resources/${id}`, { method: "PATCH", body: JSON.stringify(patch) }),

  // Responders
  getResponders: (params?: { is_active?: boolean; availability?: string }) => {
    const search = new URLSearchParams()
    if (params?.is_active !== undefined) search.set("is_active", String(params.is_active))
    if (params?.availability) search.set("availability", params.availability)
    const qs = search.toString()
    return request<Responder[]>(`/responders${qs ? `?${qs}` : ""}`, { method: "GET" })
  },

  // Assignments
  prepareAssignment: (input: AssignmentPrepareInput) =>
    request<Assignment & { score: number; reasons: string[]; simulated: boolean; note: string }>(
      "/assignments/prepare",
      { method: "POST", body: JSON.stringify(input) },
    ),
  approveAssignment: (id: string, input: AssignmentApproveInput) =>
    request<Assignment>(`/assignments/${id}/approve`, {
      method: "POST",
      body: JSON.stringify(input),
    }),
  getAssignments: (params?: { incident_id?: string }) => {
    const search = new URLSearchParams()
    if (params?.incident_id) search.set("incident_id", params.incident_id)
    const qs = search.toString()
    return request<Assignment[]>(`/assignments${qs ? `?${qs}` : ""}`, { method: "GET" })
  },

  // Generic
  post: <T = unknown>(path: string, body: unknown) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body) }),
}

export { ApiError }
export type { LoginInput, RegisterInput }

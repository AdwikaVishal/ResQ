import type { Incident, IncidentCreateInput, Resource, Paginated, User } from "@/types"

const API_BASE = (import.meta as { env: { VITE_API_BASE?: string } }).env.VITE_API_BASE || "/api"

class ApiError extends Error {
  constructor(public status: number, public error: ApiError, message: string) {
    super(message)
    this.name = "ApiError"
  }
}

async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const token = typeof window !== "undefined" ? localStorage.getItem("resq_token") : null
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
    const err: ApiError =
      body && body.error ? body.error : { code: String(res.status), message: body || res.statusText, details: [], request_id: undefined }
    throw new ApiError(res.status, err, err.message)
  }
  return body as T
}

export const api = {
  getIncidents: (params?: { status?: string; severity?: string; category?: string; limit?: number; offset?: number }) =>
    request<Paginated<Incident>>("/incidents", {
      method: "GET",
      ...(params ? { body: JSON.stringify(params) } : {}),
    }),
  getIncident: (id: string) => request<Incident>(`/incidents/${id}`),
  createIncident: (input: IncidentCreateInput) => request<Incident>("/incidents", { method: "POST", body: JSON.stringify(input) }),
  updateIncident: (id: string, patch: Partial<IncidentCreateInput>) =>
    request<Incident>(`/incidents/${id}`, { method: "PATCH", body: JSON.stringify(patch) }),
  deleteIncident: (id: string) => request<void>(`/incidents/${id}`, { method: "DELETE" }),
  getResources: () => request<Resource[]>("/resources"),
  createResource: (input: Omit<Resource, "id" | "created_at" | "updated_at">) =>
    request<Resource>("/resources", { method: "POST", body: JSON.stringify(input) }),
  login: (email: string, password: string) =>
    request<{ access_token: string; refresh_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  me: () => request<User>("/auth/me"),
}

export { ApiError }
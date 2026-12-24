export const PAGE_TITLES: Record<string, string> = {
  "/": "RESQ",
  "/login": "Sign in",
  "/register": "Register",
  "/citizen": "Citizen Home",
  "/citizen/report": "Report Incident",
  "/citizen/incidents": "My Incidents",
  "/command": "Command Center",
  "/command/incidents": "Incidents",
  "/command/map": "Incident Map",
  "/command/resources": "Resources",
  "/command/responders": "Responders",
  "/command/assignments": "Assignments",
  "/responder": "Responder Dashboard",
  "/responder/tasks": "My Tasks",
}

export function statusColor(status: string) {
  return {
    REPORTED: "bg-amber-50 text-amber-900 border border-amber-200",
    UNDER_REVIEW: "bg-charcoal-100 text-charcoal-900 border border-charcoal-200",
    VERIFIED: "bg-teal-50 text-teal-900 border border-teal-200",
    ASSIGNED: "bg-resq-50 text-resq-900 border border-resq-200",
    IN_PROGRESS: "bg-resq-50 text-resq-900 border border-resq-200",
    RESOLVED: "bg-teal-50 text-teal-900 border border-teal-200",
    CLOSED: "bg-charcoal-100 text-charcoal-900 border border-charcoal-200",
  }[status] || "bg-charcoal-100 text-charcoal-900 border border-charcoal-200"
}

export function severityColor(severity: string) {
  return {
    CRITICAL: "bg-danger-50 text-danger-900 border border-danger-200",
    HIGH: "bg-amber-50 text-amber-900 border border-amber-200",
    MEDIUM: "bg-amber-50 text-amber-900 border border-amber-200",
    LOW: "bg-teal-50 text-teal-900 border border-teal-200",
    UNKNOWN: "bg-charcoal-100 text-charcoal-900 border border-charcoal-200",
  }[severity] || "bg-charcoal-100 text-charcoal-900 border border-charcoal-200"
}

export function formatDateTime(iso: string | null | undefined) {
  if (!iso) return "—"
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    })
  } catch {
    return iso
  }
}

export function formatRelative(iso: string | null | undefined) {
  if (!iso) return "—"
  try {
    const d = new Date(iso)
    const now = new Date()
    const diffMs = now.getTime() - d.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    if (diffMins < 1) return "Just now"
    if (diffMins < 60) return `${diffMins}m ago`
    const diffHours = Math.floor(diffMins / 60)
    if (diffHours < 24) return `${diffHours}h ago`
    const diffDays = Math.floor(diffHours / 24)
    return `${diffDays}d ago`
  } catch {
    return iso
  }
}

export const INCIDENT_CATEGORIES: { value: string; label: string }[] = [
  { value: "FLOOD", label: "Flood" },
  { value: "FIRE", label: "Fire" },
  { value: "EARTHQUAKE", label: "Earthquake" },
  { value: "LANDSLIDE", label: "Landslide" },
  { value: "CYCLONE", label: "Cyclone" },
  { value: "MEDICAL", label: "Medical" },
  { value: "INFRASTRUCTURE", label: "Infrastructure" },
  { value: "OTHER", label: "Other" },
]

export const INCIDENT_SEVERITIES: { value: string; label: string }[] = [
  { value: "CRITICAL", label: "Critical" },
  { value: "HIGH", label: "High" },
  { value: "MEDIUM", label: "Medium" },
  { value: "LOW", label: "Low" },
  { value: "UNKNOWN", label: "Unknown" },
]

export const INCIDENT_STATUSES: { value: string; label: string }[] = [
  { value: "REPORTED", label: "Reported" },
  { value: "UNDER_REVIEW", label: "Under Review" },
  { value: "VERIFIED", label: "Verified" },
  { value: "ASSIGNED", label: "Assigned" },
  { value: "IN_PROGRESS", label: "In Progress" },
  { value: "RESOLVED", label: "Resolved" },
  { value: "CLOSED", label: "Closed" },
]

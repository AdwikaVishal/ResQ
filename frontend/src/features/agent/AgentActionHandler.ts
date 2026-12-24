import type { AgentAction, AgentEffect, AgentActionContext } from "./agentActionTypes"

function toastEffect(message: string): AgentEffect {
  return { kind: "toast", payload: { message } }
}

function validatePayload(payload: unknown): boolean {
  return !!payload && typeof payload === "object" && !Array.isArray(payload)
}

export function handleAction(action: AgentAction, ctx: AgentActionContext): AgentEffect[] {
  if (!isValidAction(action)) {
    return [toastEffect("Invalid agent action")]
  }

  const { type, payload } = action

  switch (type) {
    case "NavigateToIncident": {
      const p = payload as { incident_id: string }
      if (!validatePayload(payload) || typeof p.incident_id !== "string") {
        return [toastEffect("Invalid NavigateToIncident payload")]
      }
      ctx.navigate(`/command/incidents/${p.incident_id}`)
      ctx.onSelectIncident(p.incident_id)
      return [toastEffect(`Navigated to incident ${p.incident_id}`)]
    }
    case "OpenIncidentReport":
      ctx.navigate("/citizen/report")
      ctx.onOpenReport()
      return [toastEffect("Opened incident report")]
    case "ShowIncidentOnMap": {
      const p = payload as { incident_id: string }
      if (!validatePayload(payload) || typeof p.incident_id !== "string") {
        return [toastEffect("Invalid ShowIncidentOnMap payload")]
      }
      ctx.navigate("/command/map")
      ctx.onSelectIncident(p.incident_id)
      ctx.onHighlightIncident(p.incident_id)
      return [toastEffect(`Showing incident ${p.incident_id} on map`)]
    }
    case "HighlightIncident": {
      const p = payload as { incident_id: string }
      if (!validatePayload(payload) || typeof p.incident_id !== "string") {
        return [toastEffect("Invalid HighlightIncident payload")]
      }
      ctx.onHighlightIncident(p.incident_id)
      return [toastEffect(`Highlighted incident ${p.incident_id}`)]
    }
    case "OpenIncidentDetails": {
      const p = payload as { incident_id: string }
      if (!validatePayload(payload) || typeof p.incident_id !== "string") {
        return [toastEffect("Invalid OpenIncidentDetails payload")]
      }
      ctx.navigate(`/command/incidents/${p.incident_id}`)
      ctx.onSelectIncident(p.incident_id)
      return [toastEffect(`Opened incident details ${p.incident_id}`)]
    }
    case "ShowResourceResults": {
      const p = payload as { query?: string; lat?: number; lon?: number; radius_km?: number }
      if (!validatePayload(payload)) {
        return [toastEffect("Invalid ShowResourceResults payload")]
      }
      ctx.onShowResources(p)
      return [toastEffect("Showing resource results")]
    }
    case "OpenAssignmentReview":
      ctx.navigate("/command/assignments")
      return [toastEffect("Opened assignment review")]
    default:
      return [toastEffect(`Unhandled agent action: ${type}`)]
  }
}

function isValidAction(action: unknown): action is AgentAction {
  if (!action || typeof action !== "object") return false
  const a = action as Record<string, unknown>
  if (typeof a.type !== "string") return false
  if (typeof a.ts !== "string") return false
  if (typeof a.request_id !== "string") return false
  if (!validatePayload(a.payload)) return false
  const validTypes = [
    "NavigateToIncident", "OpenIncidentReport", "ShowIncidentOnMap",
    "HighlightIncident", "OpenIncidentDetails", "ShowResourceResults",
    "OpenAssignmentReview",
  ]
  return validTypes.includes(a.type as string)
}

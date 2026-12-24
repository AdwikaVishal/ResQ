import { describe, expect, it, vi, beforeEach } from "vitest"
import { handleAction } from "./AgentActionHandler"
import type { AgentAction, AgentActionType } from "./agentActionTypes"

const baseCtx = {
  navigate: vi.fn(),
  onSelectIncident: vi.fn(),
  onHighlightIncident: vi.fn(),
  onShowResources: vi.fn(),
  onOpenReport: vi.fn(),
  toast: vi.fn(),
}

function action(type: AgentActionType, payload: any): AgentAction {
  return { type, payload, ts: new Date().toISOString(), request_id: "req-1" }
}

describe("AgentActionHandler", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it("rejects invalid actions", () => {
    const effects = handleAction({ type: "Unknown", payload: {}, ts: "t", request_id: "r" } as any, baseCtx)
    expect(effects.some((e) => e.kind === "toast")).toBe(true)
    expect(baseCtx.navigate).not.toHaveBeenCalled()
  })

  it("NavigateToIncident navigates and selects", () => {
    const effects = handleAction(action("NavigateToIncident", { incident_id: "inc-1" }), baseCtx)
    expect(baseCtx.navigate).toHaveBeenCalledWith("/command/incidents/inc-1")
    expect(baseCtx.onSelectIncident).toHaveBeenCalledWith("inc-1")
    expect(effects.some((e) => e.kind === "toast")).toBe(true)
  })

  it("OpenIncidentReport navigates to report", () => {
    handleAction(action("OpenIncidentReport", {}), baseCtx)
    expect(baseCtx.navigate).toHaveBeenCalledWith("/citizen/report")
    expect(baseCtx.onOpenReport).toHaveBeenCalled()
  })

  it("ShowIncidentOnMap navigates to map, selects and highlights", () => {
    handleAction(action("ShowIncidentOnMap", { incident_id: "inc-2" }), baseCtx)
    expect(baseCtx.navigate).toHaveBeenCalledWith("/command/map")
    expect(baseCtx.onSelectIncident).toHaveBeenCalledWith("inc-2")
    expect(baseCtx.onHighlightIncident).toHaveBeenCalledWith("inc-2")
  })

  it("HighlightIncident only highlights", () => {
    handleAction(action("HighlightIncident", { incident_id: "inc-3" }), baseCtx)
    expect(baseCtx.onHighlightIncident).toHaveBeenCalledWith("inc-3")
    expect(baseCtx.navigate).not.toHaveBeenCalled()
  })

  it("OpenIncidentDetails navigates to detail and selects", () => {
    handleAction(action("OpenIncidentDetails", { incident_id: "inc-4" }), baseCtx)
    expect(baseCtx.navigate).toHaveBeenCalledWith("/command/incidents/inc-4")
    expect(baseCtx.onSelectIncident).toHaveBeenCalledWith("inc-4")
  })

  it("ShowResourceResults calls onShowResources", () => {
    handleAction(action("ShowResourceResults", { lat: 12.97, lon: 77.59, radius_km: 5 }), baseCtx)
    expect(baseCtx.onShowResources).toHaveBeenCalledWith({
      lat: 12.97,
      lon: 77.59,
      radius_km: 5,
    })
  })

  it("OpenAssignmentReview navigates to assignments", () => {
    handleAction(action("OpenAssignmentReview", {}), baseCtx)
    expect(baseCtx.navigate).toHaveBeenCalledWith("/command/assignments")
  })

  it("validates payload before executing", () => {
    handleAction(action("NavigateToIncident", { missing: true } as any), baseCtx)
    expect(baseCtx.navigate).not.toHaveBeenCalled()
  })
})

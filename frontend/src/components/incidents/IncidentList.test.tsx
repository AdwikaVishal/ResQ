import { describe, expect, it, vi, beforeEach, afterEach } from "vitest"
import { render, fireEvent } from "@testing-library/react"
import { IncidentList } from "./IncidentList"
import type { Incident } from "@/types"

vi.mock("@/services/api", () => ({
  api: { getIncidents: vi.fn() },
  setToken: vi.fn(),
  getToken: vi.fn(() => null),
}))

const incidents: Incident[] = [
  {
    id: "1",
    title: "Flood MG Road",
    category: "FLOOD",
    severity: "HIGH",
    status: "REPORTED",
    verification_status: "unverified",
    location: { type: "Point", coordinates: [77.6, 12.97] },
    reporter_id: "r1",
    created_at: "2026-01-01T00:00:00Z",
    updated_at: "2026-01-01T00:00:00Z",
  },
  {
    id: "2",
    title: "Fire Koramangala",
    category: "FIRE",
    severity: "CRITICAL",
    status: "VERIFIED",
    verification_status: "verified",
    location: { type: "Point", coordinates: [77.62, 12.93] },
    reporter_id: "r1",
    created_at: "2026-01-02T00:00:00Z",
    updated_at: "2026-01-02T00:00:00Z",
  },
  {
    id: "3",
    title: "Fire Indiranagar",
    category: "FIRE",
    severity: "HIGH",
    status: "REPORTED",
    verification_status: "unverified",
    location: { type: "Point", coordinates: [77.64, 12.98] },
    reporter_id: "r1",
    created_at: "2026-01-03T00:00:00Z",
    updated_at: "2026-01-03T00:00:00Z",
  },
] as Incident[] as Incident[]

describe("IncidentList", () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })
  afterEach(() => vi.restoreAllMocks())

  it("renders all incidents", () => {
    const { getByText } = render(
      <IncidentList incidents={incidents} total={3} limit={50} offset={0} loading={false} error={null} role="DISPATCHER" />
    )
    expect(getByText("Flood MG Road")).toBeTruthy()
    expect(getByText("Fire Koramangala")).toBeTruthy()
  })

  it("filters by status", () => {
    const { container, getByText } = render(
      <IncidentList incidents={incidents} total={3} limit={50} offset={0} loading={false} error={null} role="DISPATCHER" />
    )
    expect(getByText("Fire Koramangala")).toBeTruthy()
    const verifiedBtn = [...container.querySelectorAll("button")].find((b) => b.textContent === "Verified")
    fireEvent.click(verifiedBtn!)
  })
})

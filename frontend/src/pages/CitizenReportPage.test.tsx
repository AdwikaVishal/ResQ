import { describe, expect, it, vi, beforeEach, afterEach } from "vitest"
import { render, act, fireEvent } from "@testing-library/react"
import { MemoryRouter } from "react-router-dom"
import { CitizenReportPage } from "./CitizenReportPage"

const originalFetch = global.fetch

const mockFetch = vi.fn()

beforeEach(() => {
  mockFetch.mockClear()
  global.fetch = mockFetch
})
afterEach(() => {
  global.fetch = originalFetch
  vi.restoreAllMocks()
})

const handlers: Array<{ url: string; body: any; status: number }> = []

function respondTo(url: string, body: any, status = 200) {
  handlers.push({ url, body, status })
  mockFetch.mockImplementation((input: any) => {
    const u = String(input)
    const match = handlers.find((h) => u.includes(h.url))
    if (match) {
      return Promise.resolve({
        ok: match.status < 300,
        status: match.status,
        headers: new Headers({ "content-type": "application/json" }),
        json: () => Promise.resolve(match.body),
      } as Response)
    }
    return Promise.resolve({
      ok: false,
      status: 404,
      headers: new Headers(),
      json: () => Promise.resolve({}),
    } as Response)
  })
}

describe("CitizenReportPage", () => {
  beforeEach(() => {
    handlers.length = 0
    mockFetch.mockClear()
    global.fetch = mockFetch
    respondTo("/incidents/triage", {
      suggested_severity: "HIGH",
      missing_information: [],
      reasons: [],
      confidence: 0.8,
      human_review_required: true,
    })
    respondTo("/incidents", {
      id: "inc-123",
      status: "REPORTED",
      title: "Flood incident",
    }, 201)
  })

  it("shows validation errors for missing category on step 1", async () => {
    const { getByText, container } = render(
      <MemoryRouter>
        <CitizenReportPage />
      </MemoryRouter>
    )
    fireEvent.click(getByText(/^Next$/))
    await act(async () => {})
    expect(container.textContent).toContain("Please select an incident type.")
  })

  it("submits a report and shows the incident reference", async () => {
    const { getByText, getByLabelText, container, findByText } = render(
      <MemoryRouter>
        <CitizenReportPage />
      </MemoryRouter>
    )

    fireEvent.click(getByText("Flood"))
    await act(async () => {})
    fireEvent.click(getByText(/^Next$/))
    await act(async () => {})

    const textarea = container.querySelector("textarea") as HTMLTextAreaElement
    fireEvent.input(textarea, { target: { value: "Waterlogging after heavy rain; vehicles stranded." } })
    fireEvent.click(getByText(/^Next$/))
    await act(async () => {})

    fireEvent.change(getByLabelText(/latitude/i), { target: { value: "12.975" } })
    fireEvent.change(getByLabelText(/longitude/i), { target: { value: "77.605" } })
    fireEvent.change(getByLabelText(/address/i), { target: { value: "MG Road, Bengaluru" } })
    fireEvent.click(getByText(/^Next$/))
    await act(async () => {})

    fireEvent.click(getByText("High"))
    fireEvent.click(getByText(/^Next$/))
    await act(async () => {})

    fireEvent.click(getByText(/^Submit report$/))
    await act(async () => {})

    // Verify the create-incident fetch was made
    const createCalls = mockFetch.mock.calls.filter(([u]) => String(u).includes("/incidents") && !String(u).includes("/triage"))
    expect(createCalls.length).toBeGreaterThanOrEqual(1)
    const last = createCalls[createCalls.length - 1]
    const payload = JSON.parse(last[1].body)
    expect(payload.title).toBe("Flood incident")
    expect(payload.category).toBe("FLOOD")
    expect(payload.severity).toBe("HIGH")
    expect(payload.address).toBe("MG Road, Bengaluru")

    await act(async () => {})
    expect(await findByText(/incident reference/i)).toBeTruthy()
  })
})

import { describe, expect, it, vi, beforeEach, afterEach } from "vitest"
import { api, setToken, getToken } from "./api"

const originalFetch = global.fetch

beforeEach(() => {
  setToken(null)
  vi.spyOn(console, "error").mockImplementation(() => {})
})

afterEach(() => {
  vi.restoreAllMocks()
  global.fetch = originalFetch
})

function mockFetch(body: any, status = 200, ok = true) {
  global.fetch = vi.fn(() =>
    Promise.resolve({
      ok,
      status,
      headers: new Headers({ "content-type": "application/json" }),
      json: () => Promise.resolve(body),
    } as Response)
  )
}

describe("api", () => {
  it("login returns token and user (auth layer stores it)", async () => {
    mockFetch({ access_token: "tok1", token_type: "bearer", user: { id: "u1", email: "d@resq.local", role: "DISPATCHER" } })
    const data = await api.login({ email: "d@resq.local", password: "pw" })
    expect(data.access_token).toBe("tok1")
    expect(data.user.email).toBe("d@resq.local")
    expect(global.fetch).toHaveBeenCalledWith(
      expect.stringContaining("/auth/login"),
      expect.objectContaining({ method: "POST", headers: expect.objectContaining({ "Content-Type": "application/json" }) })
    )
  })

  it("register returns user without token", async () => {
    mockFetch({ id: "u2", email: "c@resq.local", role: "CITIZEN" }, 201)
    const data = await api.register({ email: "c@resq.local", password: "pw123456", role: "CITIZEN" })
    expect(data.email).toBe("c@resq.local")
    expect(getToken()).toBeNull()
  })

  it("getIncidents passes query params and returns paginated", async () => {
    mockFetch({ items: [], total: 0, limit: 10, offset: 0 })
    await api.getIncidents({ status: "REPORTED", limit: 10, offset: 0 })
    const [url] = (global.fetch as any).mock.calls[0]
    expect(url).toContain("status=REPORTED")
    expect(url).toContain("limit=10")
    expect(url).toContain("offset=0")
  })

  it("createIncident posts payload", async () => {
    mockFetch({ id: "i1", title: "Flood", status: "REPORTED" }, 201)
    await api.createIncident({
      title: "Flood",
      description: "Water",
      category: "FLOOD",
      location: { type: "Point", coordinates: [77.59, 12.97] },
    })
    const [url, init] = (global.fetch as any).mock.calls[0]
    expect(url).toContain("/incidents")
    expect(init.method).toBe("POST")
    const payload = JSON.parse(init.body)
    expect(payload.category).toBe("FLOOD")
    expect(payload.location.coordinates[0]).toBe(77.59)
  })

  it("throws ApiError on non-ok responses", async () => {
    mockFetch({ error: { code: "VALIDATION_ERROR", message: "Bad", details: [], request_id: null } }, 422, false)
    await expect(api.getIncidents()).rejects.toMatchObject({ status: 422 })
  })
})

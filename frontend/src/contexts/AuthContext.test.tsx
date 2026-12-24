import { describe, expect, it, vi, beforeEach, afterEach } from "vitest"
import { render, act, fireEvent } from "@testing-library/react"
import { AuthProvider, useAuth } from "./AuthContext"
import { api } from "../services/api"

const originalFetch = global.fetch

const mockLogin = vi.fn()
const mockLogout = vi.fn()

beforeEach(() => {
  vi.clearAllMocks()
  mockLogin.mockResolvedValue({
    access_token: "tok",
    token_type: "bearer",
    user: { id: "u1", email: "a@b.c", role: "CITIZEN" },
  })
  mockLogout.mockResolvedValue(undefined)
  vi.spyOn(api, "login").mockImplementation(mockLogin)
  vi.spyOn(api, "logout").mockImplementation(mockLogout)
  global.fetch = originalFetch
})
afterEach(() => {
  vi.restoreAllMocks()
  global.fetch = originalFetch
})

const TestComp = () => {
  const { user, isAuthenticated, login, logout, isLoading } = useAuth()
  if (isLoading) return <div>loading</div>
  return (
    <div>
      {user ? (
        <>
          <span data-testid="user">{user.email}</span>
          <button onClick={() => logout()}>Logout</button>
        </>
      ) : (
        <button onClick={() => login("a@b.c", "pw")}>Login</button>
      )}
      {isAuthenticated && <span data-testid="authed">yes</span>}
    </div>
  )
}

describe("AuthContext", () => {
  it("login authenticates and shows user", async () => {
    const { getByText, getByTestId, queryByTestId } = render(
      <AuthProvider>
        <TestComp />
      </AuthProvider>
    )
    await act(async () => {})
    expect(queryByTestId("user")).toBeNull()
    fireEvent.click(getByText("Login"))
    await act(async () => {})
    expect(mockLogin).toHaveBeenCalledWith({ email: "a@b.c", password: "pw" })
    expect(getByTestId("user").textContent).toBe("a@b.c")
    expect(getByTestId("authed").textContent).toBe("yes")
  })

  it("logout clears user", async () => {
    const { getByText, getByTestId, queryByTestId } = render(
      <AuthProvider>
        <TestComp />
      </AuthProvider>
    )
    await act(async () => {})
    fireEvent.click(getByText("Login"))
    await act(async () => {})
    expect(getByTestId("user")).toBeTruthy()
    fireEvent.click(getByText("Logout"))
    await act(async () => {})
    expect(mockLogout).toHaveBeenCalled()
    expect(queryByTestId("user")).toBeNull()
  })
})

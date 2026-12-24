import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react"
import type { User, RegisterInput } from "@/types"
import { api, getToken, setToken } from "@/services/api"

interface AuthContextType {
  user: User | null
  token: string | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (input: {
    email: string
    password: string
    role?: string
    full_name?: string
    phone?: string
  }) => Promise<void>
  logout: () => Promise<void>
  refreshUser: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider")
  return ctx
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setTokenState] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    let mounted = true
    const t = getToken()
    if (t) {
      setTokenState(t)
      api.me()
        .then((u) => { if (mounted) setUser(u) })
        .catch(() => { if (mounted) { setUser(null); setToken(null) } })
        .finally(() => { if (mounted) setIsLoading(false) })
    } else {
      if (mounted) setIsLoading(false)
    }
    return () => { mounted = false }
  }, [])

  const login = async (email: string, password: string) => {
    const data = await api.login({ email, password })
    setToken(data.access_token)
    setTokenState(data.access_token)
    setUser(data.user ?? null)
  }

  const register = async (input: {
    email: string
    password: string
    role?: string
    full_name?: string
    phone?: string
  }) => {
    const data = await api.register(input as RegisterInput)
    setUser(data)
  }

  const logout = async () => {
    try {
      await api.logout()
    } catch {
      // ignore logout errors; always clear local state
    }
    setToken(null)
    setTokenState(null)
    setUser(null)
  }

  const refreshUser = async () => {
    const u = await api.me()
    setUser(u)
  }

  const value = {
    user,
    token,
    isLoading,
    isAuthenticated: !!token && !!user,
    login,
    register,
    logout,
    refreshUser,
  }

  return (
    <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
  )
}

import { createContext, useContext, useEffect, useState, type ReactNode } from "react"
import { api, TOKEN_KEY } from "./api"
import type { UserRole } from "./content"

export type SessionUser = {
  id: number
  email: string
  fullName: string
  role: UserRole
  companyName: string | null
  createdAt: string
}

type UserDto = {
  id: number
  email: string
  full_name: string
  role: UserRole
  company_name: string | null
  company_description: string | null
  created_at: string
}

type TokenDto = {
  access_token: string
  user: UserDto
}

export type RegisterInput = {
  fullName: string
  email: string
  password: string
  role: UserRole
  companyName?: string
  companyDescription?: string
}

type AuthValue = {
  user: SessionUser | null
  ready: boolean
  register: (input: RegisterInput) => Promise<void>
  login: (email: string, password: string) => Promise<SessionUser>
  logout: () => void
}

const AuthContext = createContext<AuthValue | null>(null)

function toSession(user: UserDto): SessionUser {
  return {
    id: user.id,
    email: user.email,
    fullName: user.full_name,
    role: user.role,
    companyName: user.company_name,
    createdAt: user.created_at,
  }
}

function storeSession(token: string, user: SessionUser) {
  localStorage.setItem(TOKEN_KEY, token)
  return user
}

/** Session du navigateur. Le jeton reste local et est revérifié au chargement. */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<SessionUser | null>(null)
  const [ready, setReady] = useState(() => localStorage.getItem(TOKEN_KEY) === null)

  useEffect(() => {
    const token = localStorage.getItem(TOKEN_KEY)
    if (!token) return
    let cancelled = false
    api<UserDto>("/auth/me", { token })
      .then((me) => {
        if (!cancelled) setUser(toSession(me))
      })
      .catch(() => {
        localStorage.removeItem(TOKEN_KEY)
      })
      .finally(() => {
        if (!cancelled) setReady(true)
      })
    return () => {
      cancelled = true
    }
  }, [])

  async function register(input: RegisterInput) {
    // Le compte est créé, mais la session ne s'ouvre qu'après une connexion explicite.
    await api<TokenDto>("/auth/register", {
      method: "POST",
      body: {
        full_name: input.fullName,
        email: input.email,
        password: input.password,
        role: input.role,
        company_name: input.companyName ?? null,
        company_description: input.companyDescription ?? null,
      },
    })
  }

  async function login(email: string, password: string) {
    const logged = await api<TokenDto>("/auth/login", {
      method: "POST",
      body: { email, password },
    })
    const session = storeSession(logged.access_token, toSession(logged.user))
    setUser(session)
    return session
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }

  return <AuthContext.Provider value={{ user, ready, register, login, logout }}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const value = useContext(AuthContext)
  if (!value) throw new Error("La session n'est pas disponible.")
  return value
}

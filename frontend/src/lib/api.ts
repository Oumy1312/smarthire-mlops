/** Client HTTP du frontend. Le proxy Vite redirige /api vers le backend. */

export class ApiError extends Error {
  status: number
  criteria: string[]

  constructor(status: number, message: string, criteria: string[] = []) {
    super(message)
    this.status = status
    this.criteria = criteria
  }
}

type Options = {
  method?: string
  body?: unknown
  token?: string | null
}

export async function api<T>(path: string, options: Options = {}): Promise<T> {
  const headers: Record<string, string> = {}
  if (options.body !== undefined) headers["Content-Type"] = "application/json"
  if (options.token) headers.Authorization = `Bearer ${options.token}`

  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method: options.method ?? "GET",
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    })
  } catch {
    throw new ApiError(0, "Le serveur est injoignable. Démarrez le backend puis réessayez.")
  }
  return readPayload<T>(response)
}

export async function apiForm<T>(path: string, form: FormData, token: string): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api${path}`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: form,
    })
  } catch {
    throw new ApiError(0, "Le serveur est injoignable. Démarrez le backend puis réessayez.")
  }
  return readPayload<T>(response)
}

async function readPayload<T>(response: Response): Promise<T> {
  if (response.status === 204) return undefined as T
  const payload = (await response.json().catch(() => null)) as { detail?: unknown } | null
  if (!response.ok) {
    const detail = payload?.detail
    if (typeof detail === "string") throw new ApiError(response.status, detail)
    if (detail && typeof detail === "object" && "message" in detail) {
      const body = detail as { message?: string; criteria?: string[] }
      throw new ApiError(response.status, body.message ?? "Requête refusée.", body.criteria ?? [])
    }
    throw new ApiError(response.status, "Requête refusée.")
  }
  return payload as T
}

export const TOKEN_KEY = "smarthire.token"

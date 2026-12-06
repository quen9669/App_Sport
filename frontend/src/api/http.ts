// Shared plumbing of the typed API client (one file per domain next to this one):
// base URL, error type, and the `request` / `sendJson` helpers. The interfaces in
// the other files mirror the backend's Pydantic models.

// In production the interface and the API share one address: the build sets it to ''.
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

/** Fired when the backend answers 401: the app then shows the login screen. */
export const AUTH_REQUIRED_EVENT = 'app-sport:auth-required'

// Where the time of the last answer from the backend is kept (offline banner).
const LAST_SYNC_KEY = 'app-sport:last-online'

/** Error thrown when the backend answers with a non-2xx status. */
export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/** Text of an error to show to the user (one place for every page). */
export function errorText(error: unknown): string {
  return error instanceof ApiError ? error.message : 'Le backend ne répond pas.'
}

/** Message shown when a change is tried without network. */
export const OFFLINE_MESSAGE = 'Hors ligne : cette action attendra le retour du réseau.'

// Dry run (see `probeRequests`): while set, requests are only written down, never sent.
let probe: string[] | null = null

/**
 * Which GET addresses would `run` ask for? Nothing is sent: `run` is a loader such as
 * `() => fetchWeekProgress(week)`, and the answer names the data it reads. useLoad uses
 * it as the key of the kept answer (a name that stays right after minification, unlike
 * the loader's own text).
 */
export function probeRequests(run: () => unknown): string[] {
  const seen: string[] = []
  probe = seen
  try {
    run()
  } catch {
    // A loader that cannot run without data: no key, so nothing is kept for it.
  } finally {
    probe = null
  }
  return seen
}

/** Send a request and parse the JSON answer. Errors carry the backend's `detail` message. */
export async function request<T>(
  method: string,
  path: string,
  body?: BodyInit,
  headers?: HeadersInit,
): Promise<T> {
  // Offline, reading may still work (the service worker keeps the last answers),
  // but a change cannot reach the backend: say so instead of a cryptic error.
  if (probe) {
    if (method === 'GET') probe.push(path)
    return new Promise<T>(() => {}) // never answers: only used to learn the address
  }
  if (method !== 'GET' && !navigator.onLine) throw new ApiError(0, OFFLINE_MESSAGE)
  // credentials: the session cookie travels with every call (phase 6 login).
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    body,
    headers,
    credentials: 'include',
  })
  if (response.status === 401 && !path.startsWith('/api/auth/')) {
    window.dispatchEvent(new Event(AUTH_REQUIRED_EVENT))
  }
  if (!response.ok) {
    let message = `${method} ${path} failed with status ${response.status}`
    try {
      const data = (await response.json()) as { detail?: unknown }
      if (typeof data.detail === 'string') message = data.detail
      // Validation errors (422) come as a list: [{ loc: [...], msg: "..." }, ...].
      if (Array.isArray(data.detail)) {
        const first = data.detail[0] as { msg?: unknown } | undefined
        if (typeof first?.msg === 'string') message = first.msg
      }
    } catch {
      // The body was not JSON: keep the generic message.
    }
    throw new ApiError(response.status, message)
  }
  // Offline, the answer came from the service worker's cache: not a fresh one.
  if (navigator.onLine) rememberOnline()
  if (response.status === 204) return undefined as T // "No Content"
  // The caller chooses T; the backend's Pydantic models guarantee the shape.
  return (await response.json()) as T
}

function rememberOnline() {
  try {
    localStorage.setItem(LAST_SYNC_KEY, new Date().toISOString())
  } catch {
    // Private mode or full storage: the offline banner just shows no time.
  }
}

/** When the backend last answered (for "Hors ligne : données du …"), or null. */
export function lastOnline(): Date | null {
  try {
    const value = localStorage.getItem(LAST_SYNC_KEY)
    return value ? new Date(value) : null
  } catch {
    return null
  }
}

/** Same as `request`, with a JSON body. */
export const sendJson = <T>(method: string, path: string, data: unknown) =>
  request<T>(method, path, JSON.stringify(data), { 'Content-Type': 'application/json' })

/** Query string from the defined values only: {sport: 'run', days: undefined} -> "?sport=run". */
export function queryString(params: object): string {
  const entries = Object.entries(params).filter(([, value]) => value !== undefined)
  const search = new URLSearchParams(entries.map(([key, value]) => [key, String(value)]))
  return entries.length ? `?${search.toString()}` : ''
}

import { API_BASE_URL, request, sendJson } from './http'

/** Shape of the JSON returned by `GET /api/health` (mirrors the backend's HealthResponse). */
export interface HealthResponse {
  status: 'ok'
  version: string
}

export interface StravaStatus {
  configured: boolean
  connected: boolean
  athlete_id: string | null
  scope: string | null
  activity_count: number
  history_complete: boolean
}

export interface GarminStatus {
  configured: boolean
  night_count: number
  day_count: number
  latest_day: string | null
  activity_count: number
  activity_history_complete: boolean
}

export type SyncStatus = 'running' | 'success' | 'partial' | 'failed'

export interface SyncLog {
  id: number
  source: string
  kind: string
  status: SyncStatus
  started_at: string
  finished_at: string | null
  items_created: number
  items_updated: number
  error: string | null
}

export interface ImportResult {
  nights: number
  days: number
  created: number
  updated: number
  warnings: string[]
}

export const fetchHealth = () => request<HealthResponse>('GET', '/api/health')

// --- Sign-in (phase 6) ---

export interface AuthStatus {
  /** False = no password set: the app opens without a login screen. */
  enabled: boolean
  authenticated: boolean
}

export const fetchAuthStatus = () => request<AuthStatus>('GET', '/api/auth/status')

export const login = (password: string) =>
  sendJson<AuthStatus>('POST', '/api/auth/login', { password })

export const logout = () => request<void>('POST', '/api/auth/logout')

export const fetchStravaStatus = () => request<StravaStatus>('GET', '/api/strava/status')

export const fetchGarminStatus = () => request<GarminStatus>('GET', '/api/garmin/status')

export const fetchSyncLogs = (limit = 100) =>
  request<SyncLog[]>('GET', `/api/sync/logs?limit=${limit}`)

export const startStravaSync = () => request<{ status: string }>('POST', '/api/sync/strava')

export const startGarminSync = () => request<{ status: string }>('POST', '/api/sync/garmin')

export const disconnectStrava = () => request<void>('DELETE', '/api/strava/connection')

export function importHealthFile(file: File): Promise<ImportResult> {
  const form = new FormData()
  form.append('file', file)
  return request<ImportResult>('POST', '/api/import/health', form)
}

/** Strava's consent page is reached through the backend, which adds the secret parts. */
export const stravaConnectUrl = `${API_BASE_URL}/api/strava/connect`

// --- Profile, weight, goals (phase 2) ---

/** ok: nothing to do · warning: worth a look · error: broken · unknown: no data yet. */
export type MonitoringStatus = 'ok' | 'warning' | 'error' | 'unknown'

export interface SourceHealth {
  source: string // "garmin" or "strava"
  status: MonitoringStatus
  last_success_at: string | null
  last_run_at: string | null
  last_run_status: string | null
  last_error: string | null
  failures_7d: number
}

export interface Monitoring {
  status: MonitoringStatus // the worst of the checks
  checked_at: string
  started_at: string // when the app last started
  sources: SourceHealth[]
  memory: {
    status: MonitoringStatus
    used_bytes: number | null // null outside Docker
    limit_bytes: number | null
  }
  coach: {
    status: MonitoringStatus
    enabled: boolean
    month: string
    spent_eur: number // estimate; the quota lives in OmniRoute (SPT-02)
  }
  database_bytes: number | null
  activities_7d: number
  grafana_url: string | null // null: no "Ouvrir dans Grafana" button
}

export const fetchMonitoring = () => request<Monitoring>('GET', '/api/monitoring')

// --- Race predictor ---

import { request, sendJson } from './http'

export interface Exercise {
  name: string
  group: string
  bodyweight: boolean
  last_reps: number | null
  last_weight_kg: number | null
}

export interface StrengthSetInput {
  exercise: string
  reps: number
  weight_kg: number | null
  rpe: number | null
}

export interface StrengthSet extends StrengthSetInput {
  set_number: number
}

export interface StrengthSession {
  id: number
  performed_at: string
  duration_min: number | null
  notes: string | null
  activity_id: number | null
  sets: StrengthSet[]
}

export interface StrengthSessionInput {
  performed_at: string
  duration_min: number | null
  notes: string | null
  sets: StrengthSetInput[]
}

export const fetchExercises = () => request<Exercise[]>('GET', '/api/strength/exercises')

export const fetchStrengthSessions = (limit = 10) =>
  request<StrengthSession[]>('GET', `/api/strength/sessions?limit=${limit}`)

export const createStrengthSession = (session: StrengthSessionInput) =>
  sendJson<StrengthSession>('POST', '/api/strength/sessions', session)

export const deleteStrengthSession = (id: number) =>
  request<void>('DELETE', `/api/strength/sessions/${id}`)

// --- Santé screen (phase 3a) ---

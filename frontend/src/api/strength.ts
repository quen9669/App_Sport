import { request, sendJson } from './http'

export interface Exercise {
  name: string
  group: string
  bodyweight: boolean
  media: string | null
  tip: string | null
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
  activity_id?: number
  duration_min: number | null
  notes: string | null
  sets: StrengthSetInput[]
}

export const fetchExercises = () => request<Exercise[]>('GET', '/api/strength/exercises')

/** A watch strength session whose exercises were not typed yet. */
export interface UnloggedActivity {
  id: number
  name: string
  start_time: string
  duration_min: number
}

/** A set recorded by the watch: reps and weight are reliable, the exercise is only a guess. */
export interface GarminSet {
  reps: number
  weight_kg: number | null
  guess: string | null
}

export const fetchGarminSets = (activityId: number) =>
  request<GarminSet[]>('GET', `/api/strength/unlogged/${activityId}/garmin-sets`)

export const fetchUnlogged = () => request<UnloggedActivity[]>('GET', '/api/strength/unlogged')

export const fetchStrengthSessions = (limit = 10) =>
  request<StrengthSession[]>('GET', `/api/strength/sessions?limit=${limit}`)

export const createStrengthSession = (session: StrengthSessionInput) =>
  sendJson<StrengthSession>('POST', '/api/strength/sessions', session)

export const deleteStrengthSession = (id: number) =>
  request<void>('DELETE', `/api/strength/sessions/${id}`)

// --- Santé screen (phase 3a) ---

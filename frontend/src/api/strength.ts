import { request, sendJson } from './http'

/** Coaching notes shown in the session guide (only some exercises have them yet). */
export interface ExerciseGuide {
  focus: string
  steps: { title: string; text: string }[]
  do: string[]
  avoid: { text: string; why: string }[]
  advice: string
}

export interface Exercise {
  name: string
  group: string
  bodyweight: boolean
  media: string | null
  tip: string | null
  guide?: ExerciseGuide | null
  last_reps: number | null
  last_weight_kg: number | null
}

export interface StrengthSetInput {
  exercise: string
  reps: number
  weight_kg: number | null
  rpe: number | null
  // Only for sets filled in from the watch (seconds).
  duration_s?: number | null
  rest_s?: number | null
}

export interface StrengthSet extends StrengthSetInput {
  set_number: number
}

/** Muscle codes are the body-map ones; French names live in utils/muscles.ts. */
export interface StrengthSessionDetail extends StrengthSession {
  average_heartrate: number | null
  volume_kg: number
  primary_muscles: string[]
  secondary_muscles: string[]
  exercises: { exercise: string; sets: number; primary: string[]; secondary: string[] }[]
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
  activity_id?: number | null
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
  duration_s: number | null
  rest_s: number | null
}

export const fetchGarminSets = (activityId: number) =>
  request<GarminSet[]>('GET', `/api/strength/unlogged/${activityId}/garmin-sets`)

export const fetchUnlogged = () => request<UnloggedActivity[]>('GET', '/api/strength/unlogged')

export const fetchStrengthSessions = (limit = 10) =>
  request<StrengthSession[]>('GET', `/api/strength/sessions?limit=${limit}`)

export const fetchStrengthSession = (id: number) =>
  request<StrengthSessionDetail>('GET', `/api/strength/sessions/${id}`)

export const createStrengthSession = (session: StrengthSessionInput) =>
  sendJson<StrengthSession>('POST', '/api/strength/sessions', session)

export const updateStrengthSession = (id: number, session: StrengthSessionInput) =>
  sendJson<StrengthSession>('PUT', `/api/strength/sessions/${id}`, session)

export const deleteStrengthSession = (id: number) =>
  request<void>('DELETE', `/api/strength/sessions/${id}`)

// --- Santé screen (phase 3a) ---

export interface ProgressPoint {
  date: string
  max_weight_kg: number | null
  e1rm_kg: number | null
  volume_kg: number
  reps: number
}

export interface ExerciseProgress {
  exercise: string
  points: ProgressPoint[]
}

export const fetchProgress = () => request<ExerciseProgress[]>('GET', '/api/strength/progress')

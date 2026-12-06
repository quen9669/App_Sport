// Validation bounds, identical to the backend's (backend/app/api/profile.py and goals.py).
// Checking them here shows the error at once; the backend checks them again anyway.

import type { GoalKind, GoalPeriod } from '../api/goals'

export interface Range {
  min: number
  max: number
}

export const PROFILE_BOUNDS = {
  height_cm: { min: 100, max: 250 },
  max_heartrate: { min: 120, max: 230 },
  resting_heartrate: { min: 30, max: 110 },
  age: { min: 12, max: 100 },
  injuries_max_length: 2000,
} as const

export const BODY_BOUNDS = {
  weight_kg: { min: 30, max: 300 },
  body_fat_pct: { min: 3, max: 70 },
  waist_cm: { min: 40, max: 200 },
} as const

export const GOAL_TARGET_BOUNDS: Record<GoalKind, Range> = {
  strength_sessions: { min: 1, max: 14 },
  cardio_sessions: { min: 1, max: 14 },
  active_minutes: { min: 10, max: 3000 },
  distance_km: { min: 1, max: 1000 },
  training_load: { min: 10, max: 5000 },
  intensity_minutes: { min: 10, max: 3000 },
  steps: { min: 7000, max: 350000 },
  floors: { min: 1, max: 1000 },
}

// Only these goals (read from the watch's daily summary) can be set per day.
export const GOAL_DAILY_BOUNDS: Partial<Record<GoalKind, Range>> = {
  intensity_minutes: { min: 1, max: 500 },
  steps: { min: 1000, max: 50000 },
  floors: { min: 1, max: 150 },
}

/** Steps and floors are counted per day by default, everything else per week. */
export function defaultPeriod(kind: GoalKind): GoalPeriod {
  return kind === 'steps' || kind === 'floors' ? 'day' : 'week'
}

export function goalBounds(kind: GoalKind, period: GoalPeriod): Range {
  return (period === 'day' && GOAL_DAILY_BOUNDS[kind]) || GOAL_TARGET_BOUNDS[kind]
}

export const STRENGTH_BOUNDS = {
  reps: { min: 1, max: 100 },
  weight_kg: { min: 0, max: 500 },
  rpe: { min: 1, max: 10 },
  duration_min: { min: 1, max: 300 },
  max_sets: 100,
} as const

/** Strength templates; same limits as app/services/garmin_strength_workout.py. */
export const TEMPLATE_BOUNDS = {
  sets: { min: 1, max: 10 },
  reps: { min: 1, max: 100 },
  duration_s: { min: 5, max: 600 },
  weight_kg: { min: 0, max: 500 },
  rest_s: { min: 10, max: 600 },
  max_exercises: 30,
} as const

/** French error message if `value` is outside `range`, otherwise null. */
export function rangeError(value: number, range: Range, unit = ''): string | null {
  if (Number.isNaN(value)) return 'Nombre invalide'
  if (value < range.min || value > range.max) {
    const suffix = unit ? ` ${unit}` : ''
    return `Entre ${range.min} et ${range.max}${suffix}`
  }
  return null
}

/** Age in full years on `today` (one less if the birthday has not happened yet this year). */
export function ageOn(birthDate: string, today: Date = new Date()): number {
  const [year, month, day] = birthDate.split('-').map(Number) as [number, number, number]
  const beforeBirthday =
    today.getMonth() + 1 < month || (today.getMonth() + 1 === month && today.getDate() < day)
  return today.getFullYear() - year - (beforeBirthday ? 1 : 0)
}

// Same as backend/app/api/smoking.py.
export const CIGARETTE_BOUNDS: Range = { min: 1, max: 60 }

// Same as backend/app/api/race.py (distance in km here, metres there).
export const RACE_BOUNDS = {
  distance_km: { min: 0.8, max: 100 },
  elevation_gain_m: { min: 0, max: 5000 },
  target_time_s: { min: 120, max: 24 * 3600 },
}

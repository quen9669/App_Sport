import { request, sendJson } from './http'

/** One day of the Santé screen; every value may be missing. */
export interface HealthDay {
  day: string
  sleep_s: number | null
  sleep_score: number | null
  /** Minutes from midnight, negative the evening before (23:30 -> -30). */
  bedtime_min: number | null
  wake_min: number | null
  resting_hr: number | null
  hrv_ms: number | null
  /** Last known weight, carried forward until the next weigh-in. */
  weight_kg: number | null
  weight_measured_on: string | null
  steps: number | null
  floors_ascended: number | null
  floors_descended: number | null
}

export interface HealthMetrics {
  days: HealthDay[] // oldest first
  regularity: { nights: number; bedtime_sd_min: number | null; wake_sd_min: number | null }
}

export interface WeekLoad {
  week: string
  monday: string
  load: number
  sessions: number
  with_heart_rate: number
}

export interface TrainingLoad {
  weeks: WeekLoad[] // oldest first, current week last
  acute: number
  chronic: number
  acwr: number | null
  heart_rate: {
    max_hr: number | null
    resting_hr: number | null
    max_source: 'profile' | 'observed' | 'age' | null
    resting_source: 'profile' | 'garmin' | null
  }
  target: number | null // weekly target of the training load goal, if any
}

/** Garmin intensity minutes of one week (mirrors WeekIntensityOut). */
export interface WeekIntensity {
  week: string
  monday: string
  moderate: number
  vigorous: number
  total: number // moderate + 2 x vigorous, like Garmin
  days: number // days with data in the week
}

export interface IntensityMinutes {
  weeks: WeekIntensity[] // oldest first, current week last
  target: number | null // weekly target of the intensity minutes goal, if any
}

/** Garmin steps and floors of one week (mirrors WeekStepsOut). */
export interface WeekSteps {
  week: string
  monday: string
  steps_per_day: number | null // average of the days with data
  steps: number
  step_days: number
  floors_ascended: number
  floors_descended: number
  floor_days: number
}

export interface StepsAndFloors {
  weeks: WeekSteps[] // oldest first, current week last
  steps_target: number | null // steps per day of the steps goal, if any
  floors_target: number | null // floors per week of the floors goal, if any
}

// --- Map and activity detail (phase 3b) ---

export const fetchHealthMetrics = (days = 30) =>
  request<HealthMetrics>('GET', `/api/health-metrics?days=${days}`)

export const fetchTrainingLoad = (weeks = 12) =>
  request<TrainingLoad>('GET', `/api/training-load?weeks=${weeks}`)

export const fetchIntensityMinutes = (weeks = 12) =>
  request<IntensityMinutes>('GET', `/api/intensity-minutes?weeks=${weeks}`)

export const fetchStepsAndFloors = (weeks = 12) =>
  request<StepsAndFloors>('GET', `/api/steps-floors?weeks=${weeks}`)

// --- Smoke-free tracking ---

/** A day with at least one cigarette (every other day since the quit date is smoke-free). */
export interface CigaretteDay {
  day: string // "2026-10-18", local date
  cigarettes: number
  note: string | null
}

export interface SmokingMonth {
  month: string // "2026-09"
  days: number // days of the month since the quit date, up to today
  smoke_free_days: number
  cigarettes: number
}

export interface Smoking {
  quit_date: string
  quit_date_is_default: boolean
  today: string
  days_since_quit: number
  smoke_free_days: number
  cigarette_days: number
  cigarettes: number
  current_streak: number
  longest_streak: number
  months: SmokingMonth[]
  entries: CigaretteDay[] // newest first
}

export const fetchSmoking = () => request<Smoking>('GET', '/api/smoking')

/** Write (or correct) the cigarettes of one day; returns the updated counters. */
export const saveCigaretteDay = (day: string, cigarettes: number, note: string | null) =>
  sendJson<Smoking>('PUT', `/api/smoking/days/${day}`, { cigarettes, note })

export const deleteCigaretteDay = (day: string) =>
  request<Smoking>('DELETE', `/api/smoking/days/${day}`)

export const saveQuitDate = (quitDate: string) =>
  sendJson<Smoking>('PUT', '/api/smoking/quit-date', { quit_date: quitDate })

// --- Longévité (mirrors backend/app/api/longevity.py) ---

export type LongevityStatus = 'met' | 'partly' | 'below'

export type LongevityEvidence = 'established' | 'likely' | 'uncertain'

/** One long-term marker: its value, the same one a period earlier, and a verdict. */
export interface LongevityIndicator {
  key: string // "intensity_minutes", "strength_sessions", "vo2max"...
  value: number | null // null: not enough data yet
  previous: number | null // 4 weeks, 30 days or 3 months earlier (see the key)
  unit: string
  status: LongevityStatus | null // null: no public reference, or no value
  evidence: LongevityEvidence
  samples: number // days, nights or weeks behind the value
}

/** One measure in the 30 days before the quit date and in the last 30 days. */
export interface QuitComparison {
  key: string // "resting_hr", "hrv_ms", "sleep_h", "steps"
  unit: string
  before: number | null
  after: number | null
  before_days: number
  after_days: number
}

export interface Longevity {
  today: string
  indicators: LongevityIndicator[]
  smoke_free: {
    quit_date: string
    days_since_quit: number
    smoke_free_days: number
    current_streak: number
    cigarettes: number
    before_start: string
    before_end: string
    after_start: string
    comparisons: QuitComparison[]
  }
}

export const fetchLongevity = () => request<Longevity>('GET', '/api/longevity')

// --- Monitoring (mirrors backend/app/api/monitoring.py) ---

import type { ActivityRow } from './activities'
import { request, sendJson } from './http'

export type Category = 'strength' | 'cardio' | 'transport' | 'other'

export type GoalKind =
  | 'strength_sessions'
  | 'cardio_sessions'
  | 'active_minutes'
  | 'distance_km'
  | 'training_load'
  | 'intensity_minutes'
  | 'steps' // per day by default
  | 'floors' // per week by default

/** "day": the week's average day; "week": the week's total. */
export type GoalPeriod = 'day' | 'week'

export type GoalSport = 'run' | 'ride'

export type GoalStatus = 'active' | 'paused' | 'done'

export interface Goal {
  id: number
  kind: GoalKind
  target: number
  sport: GoalSport | null
  period: GoalPeriod
  start_date: string
  end_date: string | null
  status: GoalStatus
}

export interface GoalInput {
  kind: GoalKind
  target: number
  sport?: GoalSport | null
  period?: GoalPeriod
}

export interface GoalProgress {
  goal: Goal
  done: number
  achieved: boolean
  activity_ids: number[]
  session_ids: number[]
}

export interface WeekActivity extends ActivityRow {
  sport_type: string
  category: Category
  automatic_category: Category
  source: string
  /** Hidden by hand: listed greyed out, never counted. */
  hidden: boolean
  /** Maybe the same session as another activity (Garmin and Strava): can be hidden. */
  possible_duplicate: boolean
}

export interface WeekProgress {
  week: string
  previous_week: string
  next_week: string
  monday: string
  sunday: string
  goals: GoalProgress[]
  activities: WeekActivity[]
  sessions: WeekSession[]
}

/** A strength session typed in the app, as listed in the week. */
export interface WeekSession {
  id: number
  performed_at: string
  duration_min: number | null
  exercises: string[]
  set_count: number
  /** false: the same session was recorded on Strava and counts through that activity. */
  counted: boolean
}

export interface HistoryGoal {
  goal_id: number
  kind: GoalKind
  sport: GoalSport | null
  target: number
  done: number
  achieved: boolean
}

export interface HistoryWeek {
  week: string
  monday: string
  goals: HistoryGoal[]
  all_achieved: boolean
}

export interface GoalHistory {
  weeks: HistoryWeek[] // oldest first
  streak: number
}

export interface CategoryResult {
  id: number
  category: Category
  automatic_category: Category
  overridden: boolean
}

export const fetchGoals = () => request<Goal[]>('GET', '/api/goals')

export const createGoal = (goal: GoalInput) => sendJson<Goal>('POST', '/api/goals', goal)

export const updateGoal = (id: number, changes: Partial<Pick<Goal, 'target' | 'status'>>) =>
  sendJson<Goal>('PATCH', `/api/goals/${id}`, changes)

export const deleteGoal = (id: number) => request<void>('DELETE', `/api/goals/${id}`)

export const fetchWeekProgress = (week?: string) =>
  request<WeekProgress>('GET', `/api/goals/progress${week ? `?week=${week}` : ''}`)

/** `null` removes the manual correction and goes back to the automatic category. */
export const setActivityCategory = (id: number, category: Category | null) =>
  sendJson<CategoryResult>('PATCH', `/api/activities/${id}/category`, { category })

export const setActivityHidden = (id: number, hidden: boolean) =>
  sendJson<{ id: number; hidden: boolean }>('PATCH', `/api/activities/${id}/hidden`, { hidden })

export const fetchGoalHistory = (weeks = 12) =>
  request<GoalHistory>('GET', `/api/goals/history?weeks=${weeks}`)

// --- Strength sessions (phase 2b) ---

import { request, sendJson } from './http'

export interface Profile {
  height_cm: number | null
  sex: 'male' | 'female' | 'other' | null
  birth_date: string | null
  max_heartrate: number | null
  resting_heartrate: number | null
  experience_level: 'beginner' | 'intermediate' | 'advanced' | null
  injuries: string | null
  age: number | null
  updated_at: string
}

/** What the profile form sends (age and updated_at are computed by the backend). */
export type ProfileInput = Omit<Profile, 'age' | 'updated_at'>

export interface BodyMetric {
  id: number
  measured_on: string
  weight_kg: number
  body_fat_pct: number | null
  waist_cm: number | null
}

export type BodyMetricInput = Omit<BodyMetric, 'id'>

export const fetchProfile = () => request<Profile>('GET', '/api/profile')

export const saveProfile = (profile: ProfileInput) =>
  sendJson<Profile>('PUT', '/api/profile', profile)

export const fetchBodyMetrics = (days?: number) =>
  request<BodyMetric[]>('GET', `/api/body-metrics${days ? `?days=${days}` : ''}`)

export const saveBodyMetric = (metric: BodyMetricInput) =>
  sendJson<BodyMetric>('POST', '/api/body-metrics', metric)

export const deleteBodyMetric = (id: number) => request<void>('DELETE', `/api/body-metrics/${id}`)

/** A goal the weekly plan aims at: free text, an optional date, and its weight. */
export interface PlanGoal {
  text: string
  goal_date: string | null
  priority: 'main' | 'secondary'
}

export const MAX_PLAN_GOALS = 5 // mirrors app/api/profile.py

export const fetchPlanGoals = () => request<{ goals: PlanGoal[] }>('GET', '/api/plan-goals')

export const savePlanGoals = (goals: PlanGoal[]) =>
  sendJson<{ goals: PlanGoal[] }>('PUT', '/api/plan-goals', { goals })

/** Weeks a recalculation covers when the goal has no date (Réglages). */
export interface PlanSettings {
  plan_weeks: number
}

export const fetchPlanSettings = () => request<PlanSettings>('GET', '/api/plan-settings')

export const savePlanSettings = (settings: PlanSettings) =>
  sendJson<PlanSettings>('PUT', '/api/plan-settings', settings)

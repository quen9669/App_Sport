import { request, sendJson } from './http'

/** One exercise of a template: reps OR duration_s (planks), a starting load, a rest. */
export interface TemplateExercise {
  name: string
  sets: number
  reps: number | null
  duration_s: number | null
  weight_kg: number | null
  rest_s: number
}

export interface TemplateInput {
  name: string
  exercises: TemplateExercise[]
}

export interface StrengthTemplate extends TemplateInput {
  id: number
  /** Set while the template is on the watch's calendar. */
  garmin: { workout_id: number; scheduled_id: number | null; day: string; sent_at: string } | null
}

const BASE = '/api/strength/templates'

export const fetchTemplates = () => request<StrengthTemplate[]>('GET', BASE)
export const createTemplate = (data: TemplateInput) =>
  sendJson<StrengthTemplate>('POST', BASE, data)
export const updateTemplate = (id: number, data: TemplateInput) =>
  sendJson<StrengthTemplate>('PUT', `${BASE}/${id}`, data)
export const deleteTemplate = (id: number) => request<void>('DELETE', `${BASE}/${id}`)
export const sendTemplateToGarmin = (id: number, day: string) =>
  sendJson<StrengthTemplate>('POST', `${BASE}/${id}/garmin`, { day })
export const removeTemplateFromGarmin = (id: number) =>
  request<StrengthTemplate>('DELETE', `${BASE}/${id}/garmin`)

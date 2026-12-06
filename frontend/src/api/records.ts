import { request } from './http'

export type RecordSport = 'ride' | 'run' | 'strength' | 'swim' | 'ski'
/** How a value is written (units live in utils/records.ts). */
export type RecordKind = 'power' | 'time' | 'pace' | 'weight' | 'distance' | 'speed'

export interface RecordEntry {
  day: string // plain date, "2026-12-03"
  value: number
  activity_id: number | null // null for a typed strength session
  rank: 1 | 2 | 3 | null // gold, silver, bronze
}

export interface RecordMetric {
  key: string
  label: string
  kind: RecordKind
  higher_is_better: boolean
  group: string | null // strength: the exercise
  headline: boolean // shown on the overview card
  best: RecordEntry | null
  entries: RecordEntry[] // date order; empty on the overview
}

export interface SportRecords {
  sport: RecordSport
  metrics: RecordMetric[]
}

export const fetchRecordsOverview = () => request<SportRecords[]>('GET', '/api/records')
export const fetchSportRecords = (sport: RecordSport) =>
  request<SportRecords>('GET', `/api/records/${sport}`)

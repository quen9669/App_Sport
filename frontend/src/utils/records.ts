// What the records screens need to write values and sports: units, colours,
// how old a record is. One place, so the overview, the detail and the tests agree.
import type { RecordEntry, RecordKind, RecordMetric, RecordSport } from '../api/records'
import { formatNumber, formatShortDate } from './format'

export const RECORD_SPORTS: RecordSport[] = ['ride', 'run', 'strength', 'swim', 'ski']

export const SPORT_INFO: Record<RecordSport, { label: string; color: string }> = {
  ride: { label: 'Vélo', color: 'var(--sport-ride)' },
  run: { label: 'Course à pied', color: 'var(--sport-run)' },
  strength: { label: 'Musculation', color: 'var(--sport-strength)' },
  swim: { label: 'Natation', color: 'var(--sport-swim)' },
  ski: { label: 'Ski alpin', color: 'var(--sport-ski)' },
}

export function isRecordSport(value: string | undefined): value is RecordSport {
  return RECORD_SPORTS.some((sport) => sport === value)
}

/** 1490 s -> "24:50", 3690 s -> "1:01:30". */
export function formatClock(seconds: number): string {
  const total = Math.round(seconds)
  const h = Math.floor(total / 3600)
  const m = Math.floor((total % 3600) / 60)
  const s = total % 60
  const two = (n: number) => String(n).padStart(2, '0')
  return h > 0 ? `${h}:${two(m)}:${two(s)}` : `${m}:${two(s)}`
}

export function formatRecordValue(kind: RecordKind, value: number): string {
  switch (kind) {
    case 'power':
      return `${Math.round(value)} W`
    case 'time':
      return formatClock(value)
    case 'pace':
      return `${formatClock(value)} /100 m`
    case 'weight':
      return `${formatNumber(value)} kg`
    case 'distance':
      return value >= 1000 ? `${formatNumber(value / 1000)} km` : `${Math.round(value)} m`
    case 'speed':
      return `${formatNumber(value)} km/h`
  }
}

export const MEDAL_NAMES = { 1: 'or', 2: 'argent', 3: 'bronze' } as const

/** Age of a record, to fade the old ones: recent (< 3 months), mid (< 1 year), old. */
export type RecordAge = 'recent' | 'mid' | 'old'

export function recordAge(day: string, today: Date = new Date()): RecordAge {
  const days = (today.getTime() - new Date(`${day}T12:00:00Z`).getTime()) / 86_400_000
  if (days < 92) return 'recent'
  return days < 366 ? 'mid' : 'old'
}

/** "3 déc." for this year's records, "mars 2025" for the older ones. */
export function formatRecordDate(day: string, today: Date = new Date()): string {
  const year = Number(day.slice(0, 4))
  if (year === today.getFullYear()) return formatShortDate(day)
  return new Date(`${day}T12:00:00Z`).toLocaleDateString('fr-FR', {
    timeZone: 'UTC',
    month: 'short',
    year: 'numeric',
  })
}

/** Name shown on a card row: the exercise for strength, else the metric label. */
export function metricTitle(metric: RecordMetric): string {
  return metric.group ?? metric.label
}

export interface ChartRow {
  t: number // timestamp (ms), the x axis
  day: string
  value: number
  record: number // the best value reached up to that day (the record's progression)
  rank: RecordEntry['rank']
  activityId: number | null
}

/** One row per outing, with the record as it stood that day, for the evolution curve. */
export function chartRows(metric: RecordMetric): ChartRow[] {
  let best: number | null = null
  return metric.entries.map((entry) => {
    const better =
      best === null || (metric.higher_is_better ? entry.value > best : entry.value < best)
    if (better) best = entry.value
    return {
      t: new Date(`${entry.day}T12:00:00Z`).getTime(),
      day: entry.day,
      value: entry.value,
      record: best as number,
      rank: entry.rank,
      activityId: entry.activity_id,
    }
  })
}

export const PERIODS = [
  { id: 'all', label: 'Tout', months: null },
  { id: '12m', label: '12 mois', months: 12 },
  { id: '3m', label: '3 mois', months: 3 },
] as const
export type PeriodId = (typeof PERIODS)[number]['id']

/** Keeps the rows of the last `months` months (all of them when null). */
export function inPeriod(rows: ChartRow[], months: number | null, today: Date = new Date()) {
  if (months === null) return rows
  const from = new Date(today)
  from.setMonth(from.getMonth() - months)
  return rows.filter((row) => row.t >= from.getTime())
}

/** The three medals of a metric, best first. */
export function podium(metric: RecordMetric): RecordEntry[] {
  return metric.entries
    .filter((entry) => entry.rank !== null)
    .sort((a, b) => (a.rank ?? 0) - (b.rank ?? 0))
}

/** Change of the record over a period: the best value of the period against the one before it. */
export function progression(
  metric: RecordMetric,
  months: number,
  today: Date = new Date(),
): { delta: number; percent: number } | null {
  const rows = chartRows(metric)
  const from = new Date(today)
  from.setMonth(from.getMonth() - months)
  const before = rows.filter((row) => row.t < from.getTime()).at(-1)
  const last = rows.at(-1)
  if (!before || !last || before.record === 0) return null
  // Positive = better, whatever the direction (a shorter time is progress).
  const gain = metric.higher_is_better ? last.record - before.record : before.record - last.record
  return { delta: gain, percent: (gain / before.record) * 100 }
}

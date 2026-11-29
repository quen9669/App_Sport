// Small value helpers shared by the Santé tabs.
import { type HealthDay } from '../../api/health'
import { formatNumber } from '../../utils/format'
import { round, type TrendPoint } from '../../utils/health'

export const sleepHours = (day: HealthDay) => (day.sleep_s === null ? null : day.sleep_s / 3600)

/** A chart only makes sense with at least two values. */
export const hasData = (points: TrendPoint[]) => points.filter((p) => p.value !== null).length >= 2

// Where the max HR comes from, shown after its value.
export const MAX_SOURCE_NOTE = {
  profile: '',
  observed: ' (la plus haute mesurée par ta montre sur un an)',
  age: ' (estimée d’après ton âge)',
} as const

export function formatOrNull(value: number | null, digits: number): string | null {
  const rounded = round(value, digits)
  return rounded === null ? null : formatNumber(rounded, digits)
}

export function withUnit(value: number | null, unit: string): string | null {
  const text = formatOrNull(value, 0)
  return text === null ? null : `${text} ${unit}`
}

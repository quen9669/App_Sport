import { describe, expect, it } from 'vitest'

import type { RecordMetric } from '../api/records'
import {
  chartRows,
  formatClock,
  formatRecordDate,
  formatRecordValue,
  inPeriod,
  podium,
  progression,
  recordAge,
} from './records'

const TODAY = new Date('2026-12-06T12:00:00Z')

function metric(higher: boolean, values: [string, number, 1 | 2 | 3 | null][]): RecordMetric {
  return {
    key: 'k',
    label: 'l',
    kind: higher ? 'power' : 'time',
    higher_is_better: higher,
    group: null,
    headline: true,
    best: null,
    entries: values.map(([day, value, rank]) => ({ day, value, rank, activity_id: null })),
  }
}

describe('values', () => {
  it('writes each kind in its unit', () => {
    expect(formatClock(2952)).toBe('49:12')
    expect(formatClock(6690)).toBe('1:51:30')
    expect(formatRecordValue('power', 271.4)).toBe('271 W')
    expect(formatRecordValue('pace', 108)).toBe('1:48 /100 m')
    expect(formatRecordValue('weight', 82.5)).toBe('82,5 kg')
    expect(formatRecordValue('distance', 800)).toBe('800 m')
    expect(formatRecordValue('distance', 42000)).toBe('42 km')
    expect(formatRecordValue('speed', 86.4)).toBe('86,4 km/h')
  })
})

describe('age of a record', () => {
  it('fades recent, mid and old records', () => {
    expect(recordAge('2026-11-20', TODAY)).toBe('recent')
    expect(recordAge('2026-03-01', TODAY)).toBe('mid')
    expect(recordAge('2025-03-01', TODAY)).toBe('old')
  })
  it('writes the day for this year and the month for older ones', () => {
    expect(formatRecordDate('2026-12-03', TODAY)).toBe('3 déc.')
    expect(formatRecordDate('2025-03-15', TODAY)).toBe('mars 2025')
  })
})

describe('evolution', () => {
  const power = metric(true, [
    ['2025-12-01', 200, null],
    ['2026-03-01', 250, 3],
    ['2026-06-01', 240, null],
    ['2026-12-03', 300, 1],
  ])

  it('follows the record as it stood each day', () => {
    expect(chartRows(power).map((r) => r.record)).toEqual([200, 250, 250, 300])
  })

  it('for a time, a lower value is the record', () => {
    const run = metric(false, [
      ['2026-01-01', 1600, null],
      ['2026-02-01', 1500, 1],
      ['2026-03-01', 1550, null],
    ])
    expect(chartRows(run).map((r) => r.record)).toEqual([1600, 1500, 1500])
  })

  it('keeps the rows of a period', () => {
    expect(inPeriod(chartRows(power), 3, TODAY)).toHaveLength(1)
    expect(inPeriod(chartRows(power), null, TODAY)).toHaveLength(4)
  })

  it('gives the gain over 12 months, positive when better', () => {
    const gain = progression(power, 12, TODAY)
    expect(gain?.delta).toBe(100)
    expect(gain?.percent).toBeCloseTo(50)
    const run = metric(false, [
      ['2025-01-01', 1600, null],
      ['2026-02-01', 1500, 1],
    ])
    expect(progression(run, 12, TODAY)?.delta).toBe(100)
  })

  it('has no gain without a record older than the period', () => {
    expect(progression(metric(true, [['2026-11-01', 200, 1]]), 12, TODAY)).toBeNull()
  })

  it('lists the podium best first', () => {
    expect(podium(power).map((e) => e.rank)).toEqual([1, 3])
  })
})

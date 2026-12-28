import { describe, expect, it } from 'vitest'

import type { PlanSession } from '../api/coach'
import { diffWeek } from './planDiff'

const session = (day: string, kind: string, title: string, minutes = 40): PlanSession =>
  ({ day, kind, title, duration_min: minutes, intensity: '', details: '', why: 'x' }) as PlanSession

describe('diffWeek', () => {
  it('tells new, changed and unchanged sessions, and lists the removed ones', () => {
    const accepted = [
      session('2026-12-29', 'run', 'Course Z2', 45),
      session('2026-12-30', 'strength', 'Renfo A'),
      session('2026-12-31', 'walk', 'Marche'),
    ]
    const proposed = [
      session('2026-12-29', 'run', 'Course Z2', 45), // same
      session('2026-12-30', 'strength', 'Renfo A allégé', 30), // changed
      session('2027-01-02', 'run', 'Sortie longue'), // new
    ]
    const diff = diffWeek(proposed, accepted)
    expect(diff.changes).toEqual(['same', 'changed', 'new'])
    expect(diff.removed.map((s) => s.title)).toEqual(['Marche'])
  })

  it('matches each accepted session only once', () => {
    const accepted = [session('2026-12-29', 'run', 'Course')]
    const proposed = [session('2026-12-29', 'run', 'Course'), session('2026-12-29', 'run', 'Autre')]
    expect(diffWeek(proposed, accepted).changes).toEqual(['same', 'new'])
  })
})

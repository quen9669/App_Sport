// Accueil: today's session with its exercises, the watch mark, and the next days.
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { CoachPlan } from '../api/coach'
import { clearLoadCache } from '../hooks/useLoad'
import { fakeBackend } from '../test/fakeBackend'
import TodayPlan from './TodayPlan'

const base = { duration_min: 40, intensity: '', details: '', why: 'x' }
const thisWeek: CoachPlan = {
  id: 1,
  coach: 'training',
  week_start: '2026-12-14',
  summary: 's',
  status: 'accepted',
  sessions: [
    {
      ...base,
      day: '2026-12-17',
      kind: 'strength',
      title: 'Renfo B',
      garmin: { workout_id: 1, sent_at: '2026-12-15T10:00:00Z' },
      exercises: [
        { name: 'Hip thrust', sets: 4, reps: 10, duration_s: null, weight_kg: null, rest_s: 60 },
      ],
    },
    { ...base, day: '2026-12-18', kind: 'run', title: 'Course' },
  ],
}
const nextWeek: CoachPlan = {
  ...thisWeek,
  id: 2,
  week_start: '2026-12-21',
  sessions: [{ ...base, day: '2026-12-21', kind: 'ski', title: 'Ski' }],
}

function mount(plans: { this_week: CoachPlan | null; next_week: CoachPlan | null }) {
  fakeBackend({ 'GET /api/coach/plans/current': { ...plans, pace_targets: {} } })
  render(
    <MemoryRouter>
      <TodayPlan today="2026-12-17" />
    </MemoryRouter>,
  )
}

beforeEach(() => clearLoadCache())
afterEach(() => vi.unstubAllGlobals())

describe('TodayPlan', () => {
  it('shows the session with its emoji, the watch mark, exercises and the next days', async () => {
    mount({ this_week: thisWeek, next_week: nextWeek })
    const card = await screen.findByRole('link')
    expect(card).toHaveAttribute('href', '/plan')
    expect(card).toHaveTextContent('🏋️ Renfo B ⌚')
    expect(card).toHaveTextContent('Hip thrust')
    // Friday run, and Monday's ski from NEXT week's plan.
    expect(card).toHaveTextContent('ven. 🏃')
    expect(card).toHaveTextContent('lun. 🎿')
  })

  it('still says when nothing is planned, or no plan exists', async () => {
    mount({ this_week: { ...thisWeek, sessions: [] }, next_week: null })
    expect(await screen.findByText('Rien de prévu')).toBeInTheDocument()
  })

  it('points to the coach without a plan', async () => {
    mount({ this_week: null, next_week: null })
    expect(await screen.findByText(/Pas de plan accepté/)).toBeInTheDocument()
  })
})

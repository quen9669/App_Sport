// Unit tests for the goal card: save, and the recalculation hand-off to the coach.
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { clearLoadCache } from '../hooks/useLoad'
import { fakeBackend } from '../test/fakeBackend'
import { takePendingQuestion } from '../utils/strengthGoals'
import PlanGoalCard, { RECALCULATE_QUESTION } from './PlanGoalCard'

afterEach(() => {
  vi.unstubAllGlobals()
  clearLoadCache()
})

describe('PlanGoalCard', () => {
  it('saves the goal then hands the recalculation question to the coach', async () => {
    const saved = { main_goal: 'Forme ski', main_goal_date: '2027-02-18' }
    const fetchMock = fakeBackend({ 'GET /api/main-goal': saved, 'PUT /api/main-goal': saved })
    render(
      <MemoryRouter>
        <PlanGoalCard />
      </MemoryRouter>,
    )
    expect(await screen.findByLabelText('Objectif')).toHaveValue('Forme ski')
    expect(screen.getByLabelText('Date')).toHaveValue('2027-02-18')

    fireEvent.click(screen.getByRole('button', { name: 'Recalculer mon plan' }))

    await waitFor(() => expect(takePendingQuestion()).toBe(RECALCULATE_QUESTION))
    const put = fetchMock.mock.calls.find(([, init]) => init?.method === 'PUT')
    expect(JSON.parse(String(put?.[1]?.body))).toEqual(saved)
  })

  it('shows the fresh goal when an older kept answer was shown first', async () => {
    // First visit: nothing saved yet, so the empty answer is kept for the next visit.
    fakeBackend({ 'GET /api/main-goal': { main_goal: null, main_goal_date: null } })
    const first = render(
      <MemoryRouter>
        <PlanGoalCard />
      </MemoryRouter>,
    )
    expect(await screen.findByLabelText('Objectif')).toHaveValue('')
    first.unmount()

    // Next visit: the kept empty answer shows at once, then the real goal replaces it.
    fakeBackend({
      'GET /api/main-goal': { main_goal: 'Forme ski', main_goal_date: '2027-02-18' },
    })
    render(
      <MemoryRouter>
        <PlanGoalCard />
      </MemoryRouter>,
    )
    await waitFor(() => expect(screen.getByLabelText('Objectif')).toHaveValue('Forme ski'))
    expect(screen.getByLabelText('Date')).toHaveValue('2027-02-18')
  })
})

// Unit tests for the goals card: several goals, save, and the recalculation hand-off.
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

const ski = { text: 'Forme ski', goal_date: '2027-02-18', priority: 'main' }

function renderCard() {
  render(
    <MemoryRouter>
      <PlanGoalCard />
    </MemoryRouter>,
  )
}

const sentGoals = (fetchMock: ReturnType<typeof fakeBackend>) => {
  const put = fetchMock.mock.calls.find(([, init]) => init?.method === 'PUT')
  return JSON.parse(String(put?.[1]?.body)).goals
}

describe('PlanGoalCard', () => {
  it('saves the goals then hands the recalculation question to the coach', async () => {
    const fetchMock = fakeBackend({
      'GET /api/plan-goals': { goals: [ski] },
      'PUT /api/plan-goals': { goals: [ski] },
    })
    renderCard()
    expect(await screen.findByLabelText('Objectif')).toHaveValue('Forme ski')
    expect(screen.getByLabelText('Date (facultative)')).toHaveValue('2027-02-18')

    fireEvent.click(screen.getByRole('button', { name: 'Recalculer mon plan' }))

    await waitFor(() => expect(takePendingQuestion()).toBe(RECALCULATE_QUESTION))
    expect(sentGoals(fetchMock)).toEqual([ski])
  })

  it('adds a second goal, drops empty rows and sends both with their priority', async () => {
    const fetchMock = fakeBackend({
      'GET /api/plan-goals': { goals: [ski] },
      'PUT /api/plan-goals': { goals: [] },
    })
    renderCard()
    await screen.findByLabelText('Objectif')

    fireEvent.click(screen.getByRole('button', { name: 'Ajouter un objectif' }))
    fireEvent.click(screen.getByRole('button', { name: 'Ajouter un objectif' }))
    const texts = screen.getAllByLabelText('Objectif')
    fireEvent.change(texts[1]!, { target: { value: '10 km' } }) // third row stays empty
    fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }))

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('enregistrés'))
    expect(sentGoals(fetchMock)).toEqual([
      ski,
      { text: '10 km', goal_date: null, priority: 'secondary' },
    ])
  })

  it('shows the fresh goals when an older kept answer was shown first', async () => {
    // First visit: nothing saved yet, so the empty answer is kept for the next visit.
    fakeBackend({ 'GET /api/plan-goals': { goals: [] } })
    const first = render(
      <MemoryRouter>
        <PlanGoalCard />
      </MemoryRouter>,
    )
    expect(await screen.findByLabelText('Objectif')).toHaveValue('')
    first.unmount()

    // Next visit: the kept empty answer shows at once, then the real goals replace it.
    fakeBackend({ 'GET /api/plan-goals': { goals: [ski] } })
    renderCard()
    await waitFor(() => expect(screen.getByLabelText('Objectif')).toHaveValue('Forme ski'))
    expect(screen.getByLabelText('Date (facultative)')).toHaveValue('2027-02-18')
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

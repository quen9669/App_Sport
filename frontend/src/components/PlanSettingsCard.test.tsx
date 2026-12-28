// Unit test for the plan settings card (weeks covered without a goal date).
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { clearLoadCache } from '../hooks/useLoad'
import { fakeBackend } from '../test/fakeBackend'
import PlanSettingsCard from './PlanSettingsCard'

afterEach(() => {
  vi.unstubAllGlobals()
  clearLoadCache()
})

describe('PlanSettingsCard', () => {
  it('shows the saved number of weeks and saves a new one', async () => {
    const fetchMock = fakeBackend({
      'GET /api/plan-settings': { plan_weeks: 3 },
      'PUT /api/plan-settings': { plan_weeks: 5 },
    })
    render(<PlanSettingsCard />)
    const input = await screen.findByLabelText('Semaines sans date d’objectif')
    expect(input).toHaveValue(3)

    fireEvent.change(input, { target: { value: '5' } })
    fireEvent.click(screen.getByRole('button', { name: 'Enregistrer' }))

    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('Enregistré.'))
    const put = fetchMock.mock.calls.find(([, init]) => init?.method === 'PUT')
    expect(JSON.parse(String(put?.[1]?.body))).toEqual({ plan_weeks: 5 })
  })
})

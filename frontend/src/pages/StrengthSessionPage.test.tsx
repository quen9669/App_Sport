import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { describe, expect, it, vi } from 'vitest'

import { fakeBackend } from '../test/fakeBackend'
import StrengthSessionPage from './StrengthSessionPage'

// The drawing library is not what is tested here.
vi.mock('../components/MuscleMap', () => ({ default: () => <div>carte des muscles</div> }))

describe('StrengthSessionPage', () => {
  it('shows the numbers, the muscles of each exercise and the sets with their rest', async () => {
    fakeBackend({
      'GET /api/strength/sessions/3': {
        id: 3,
        performed_at: '2026-12-04T17:00:00Z',
        duration_min: 67,
        notes: null,
        activity_id: 7,
        average_heartrate: 100,
        volume_kg: 1200,
        primary_muscles: ['quadriceps'],
        secondary_muscles: ['gluteal'],
        exercises: [
          { exercise: 'Leg extension', sets: 1, primary: ['quadriceps'], secondary: ['gluteal'] },
        ],
        sets: [
          {
            exercise: 'Leg extension',
            set_number: 1,
            reps: 12,
            weight_kg: 100,
            rpe: null,
            duration_s: 43,
            rest_s: 120,
          },
        ],
      },
    })

    render(
      <MemoryRouter initialEntries={['/muscu/3']}>
        <Routes>
          <Route path="/muscu/:id" element={<StrengthSessionPage />} />
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByText('100 bpm')).toBeInTheDocument()
    expect(screen.getByText('Principal : Quadriceps · Secondaire : Fessiers')).toBeInTheDocument()
    expect(screen.getByText('2:00')).toBeInTheDocument() // rest
    expect(screen.getAllByText('0:43')).toHaveLength(2) // training time + the set
    expect(await screen.findByText('carte des muscles')).toBeInTheDocument()
  })
})

import { MemoryRouter } from 'react-router-dom'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { Exercise, StrengthSessionInput } from '../api/strength'
import { fakeBackend } from '../test/fakeBackend'
import StrengthPage from './StrengthPage'

afterEach(() => {
  vi.unstubAllGlobals()
  localStorage.clear()
})

const exercises: Exercise[] = [
  {
    name: 'Squat',
    group: 'Jambes',
    bodyweight: false,
    media: null,
    tip: null,
    last_reps: 8,
    last_weight_kg: 80,
  },
  {
    name: 'Tractions',
    group: 'Dos',
    bodyweight: true,
    media: null,
    tip: null,
    last_reps: null,
    last_weight_kg: null,
  },
]

describe('StrengthPage', () => {
  it('logs sets with the last load pre-filled, repeats one and saves the session', async () => {
    let saved: StrengthSessionInput | null = null
    fakeBackend({
      'GET /api/strength/exercises': exercises,
      'GET /api/strength/sessions': [],
      'GET /api/strength/progress': [],
      'GET /api/strength/unlogged': [],
      'GET /api/strength/templates': [],
      'POST /api/strength/sessions': (_url: string, init?: RequestInit) => {
        saved = JSON.parse(String(init?.body)) as StrengthSessionInput
        return { id: 1, activity_id: null, ...saved }
      },
    })

    render(
      <MemoryRouter>
        <StrengthPage />
      </MemoryRouter>,
    )
    await screen.findByRole('button', { name: 'Squat' })
    await userEvent.click(screen.getByRole('button', { name: 'Squat' }))
    expect(screen.getByLabelText('Charge (kg)')).toHaveValue('80')

    await userEvent.click(screen.getByRole('button', { name: 'Ajouter la série' }))
    await userEvent.click(screen.getByRole('button', { name: 'Répéter la série' }))
    expect(screen.getByRole('heading', { name: '2 séries' })).toBeInTheDocument()

    await userEvent.type(screen.getByLabelText('Durée (min)'), '55')
    await userEvent.click(screen.getByRole('button', { name: 'Terminer la séance' }))

    expect(await screen.findByText('Séance enregistrée. Bravo !')).toBeInTheDocument()
    expect(saved).toMatchObject({
      duration_min: 55,
      sets: [
        { exercise: 'Squat', reps: 8, weight_kg: 80, rpe: null },
        { exercise: 'Squat', reps: 8, weight_kg: 80, rpe: null },
      ],
    })
    expect(localStorage.getItem('app-sport:strength-draft')).toBeNull()
  })

  it('accepts a free exercise and checks the bounds', async () => {
    fakeBackend({
      'GET /api/strength/exercises': exercises,
      'GET /api/strength/sessions': [],
      'GET /api/strength/progress': [],
      'GET /api/strength/unlogged': [],
      'GET /api/strength/templates': [],
    })

    render(
      <MemoryRouter>
        <StrengthPage />
      </MemoryRouter>,
    )
    await screen.findByRole('button', { name: 'Squat' })
    await userEvent.click(screen.getByRole('button', { name: 'Autre exercice…' }))
    await userEvent.type(screen.getByLabelText('Nom de l’exercice'), 'Hack squat')
    await userEvent.type(screen.getByLabelText('Répétitions'), '200')
    await userEvent.click(screen.getByRole('button', { name: 'Ajouter la série' }))

    expect(screen.getByRole('alert')).toHaveTextContent('Entre 1 et 100 répétitions')

    await userEvent.clear(screen.getByLabelText('Répétitions'))
    await userEvent.type(screen.getByLabelText('Répétitions'), '12')
    await userEvent.click(screen.getByRole('button', { name: 'Ajouter la série' }))
    expect(screen.getByLabelText('Répétitions série 1')).toHaveValue('12')
  })

  it('fills in a past watch session and links it to the activity', async () => {
    let saved: StrengthSessionInput | null = null
    fakeBackend({
      'GET /api/strength/exercises': exercises,
      'GET /api/strength/sessions': [],
      'GET /api/strength/progress': [],
      'GET /api/strength/unlogged': [
        { id: 7, name: 'Musculation', start_time: '2026-12-04T17:00:00Z', duration_min: 50 },
      ],
      'POST /api/strength/sessions': (_url: string, init?: RequestInit) => {
        saved = JSON.parse(String(init?.body)) as StrengthSessionInput
        return { id: 1, activity_id: 7, ...saved }
      },
    })

    render(
      <MemoryRouter>
        <StrengthPage />
      </MemoryRouter>,
    )
    await userEvent.click(await screen.findByRole('button', { name: /Ajouter les exercices/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Squat' }))
    await userEvent.click(screen.getByRole('button', { name: 'Ajouter la série' }))
    await userEvent.click(screen.getByRole('button', { name: 'Terminer la séance' }))

    expect(await screen.findByText('Séance enregistrée. Bravo !')).toBeInTheDocument()
    expect(saved).toMatchObject({
      activity_id: 7,
      performed_at: '2026-12-04T17:00:00Z',
      duration_min: 50,
    })
  })

  it('names the sets Garmin recorded and saves them linked to the activity', async () => {
    let saved: StrengthSessionInput | null = null
    fakeBackend({
      'GET /api/strength/exercises': exercises,
      'GET /api/strength/sessions': [],
      'GET /api/strength/progress': [],
      'GET /api/strength/unlogged': [
        { id: 7, name: 'Musculation', start_time: '2026-12-04T17:00:00Z', duration_min: 50 },
      ],
      'GET /api/strength/unlogged/7/garmin-sets': [
        { reps: 10, weight_kg: 120, guess: 'LEG_PRESS' },
        { reps: 8, weight_kg: null, guess: null },
      ],
      'POST /api/strength/sessions': (_url: string, init?: RequestInit) => {
        saved = JSON.parse(String(init?.body)) as StrengthSessionInput
        return { id: 1, activity_id: 7, ...saved }
      },
    })

    render(
      <MemoryRouter>
        <StrengthPage />
      </MemoryRouter>,
    )
    await userEvent.click(await screen.findByRole('button', { name: /Ajouter les exercices/ }))
    expect(await screen.findByText(/Ta montre a noté 2 séries/)).toBeInTheDocument()
    await userEvent.click(screen.getAllByText('Choisir l’exercice…')[0]!)
    await userEvent.click(screen.getAllByRole('button', { name: 'Squat' })[0]!)
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer la séance' }))

    expect(await screen.findByText('Séance enregistrée. Bravo !')).toBeInTheDocument()
    expect(saved).toMatchObject({
      activity_id: 7,
      sets: [
        { exercise: 'Squat', reps: 10, weight_kg: 120 },
        { exercise: 'Squat', reps: 8, weight_kg: null },
      ],
    })
  })
})

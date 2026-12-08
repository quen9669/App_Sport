import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { Exercise } from '../api/strength'
import type { StrengthTemplate } from '../api/strengthTemplates'
import { fakeBackend } from '../test/fakeBackend'
import { clearLoadCache } from '../hooks/useLoad'
import StrengthTemplates from './StrengthTemplates'

beforeEach(() => clearLoadCache())
afterEach(() => vi.unstubAllGlobals())

const exercise = (name: string, group: string): Exercise => ({
  name,
  group,
  bodyweight: false,
  media: null,
  tip: null,
  last_reps: null,
  last_weight_kg: null,
})
const exercises = [exercise('Soulevé de terre', 'Dos'), exercise('Gainage', 'Abdos')]

const template: StrengthTemplate = {
  id: 1,
  name: 'Full body',
  exercises: [
    { name: 'Soulevé de terre', sets: 3, reps: 10, duration_s: null, weight_kg: 100, rest_s: 90 },
  ],
  garmin: null,
}

describe('StrengthTemplates', () => {
  it('sends a template to the watch on the chosen day', async () => {
    let sent: unknown = null
    fakeBackend({
      'GET /api/strength/templates': [template],
      'POST /api/strength/templates/1/garmin': (_url: string, init?: RequestInit) => {
        sent = JSON.parse(String(init?.body))
        return {
          ...template,
          garmin: { workout_id: 7, scheduled_id: 8, day: '2030-01-02', sent_at: '' },
        }
      },
    })
    render(<StrengthTemplates exercises={exercises} progress={[]} />)

    await screen.findByText('Full body')
    await userEvent.click(screen.getByText('1 exercices'))
    expect(screen.getByText('Soulevé de terre : 3 × 10 à 100 kg')).toBeInTheDocument()

    const day = screen.getByLabelText('Jour de Full body')
    await userEvent.clear(day)
    await userEvent.type(day, '2030-01-02')
    await userEvent.click(screen.getByRole('button', { name: 'Envoyer Full body sur ma Garmin' }))
    expect(sent).toEqual({ day: '2030-01-02' })
  })

  it('creates a template, with a timed exercise', async () => {
    let saved: { name: string; exercises: unknown[] } | null = null
    fakeBackend({
      'GET /api/strength/templates': [],
      'POST /api/strength/templates': (_url: string, init?: RequestInit) => {
        saved = JSON.parse(String(init?.body))
        return { id: 2, garmin: null, ...saved }
      },
    })
    render(<StrengthTemplates exercises={exercises} progress={[]} />)

    await userEvent.click(await screen.findByRole('button', { name: 'Nouvelle séance type' }))
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Donne un nom')

    await userEvent.type(screen.getByLabelText('Nom de la séance'), 'Abdos')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer' }))
    expect(screen.getByRole('alert')).toHaveTextContent('choisis un exercice')

    await userEvent.selectOptions(screen.getByLabelText('Exercice 1'), 'Gainage')
    await userEvent.click(screen.getByLabelText('Exercice au temps'))
    const seconds = screen.getByLabelText('Secondes')
    await userEvent.clear(seconds)
    await userEvent.type(seconds, '45')
    await userEvent.click(screen.getByRole('button', { name: 'Enregistrer' }))

    expect(saved).toEqual({
      name: 'Abdos',
      exercises: [
        { name: 'Gainage', sets: 3, reps: null, duration_s: 45, weight_kg: null, rest_s: 90 },
      ],
    })
  })

  it('shows a template on the watch and lets you take it back', async () => {
    const onWatch = {
      ...template,
      garmin: { workout_id: 7, scheduled_id: 8, day: '2030-01-02', sent_at: '' },
    }
    let removed = false
    fakeBackend({
      'GET /api/strength/templates': [onWatch],
      'DELETE /api/strength/templates/1/garmin': () => {
        removed = true
        return template
      },
    })
    render(<StrengthTemplates exercises={exercises} progress={[]} />)

    const item = (await screen.findByText('Full body')).closest('li') as HTMLElement
    expect(within(item).getByText(/Sur ta Garmin le/)).toBeInTheDocument()
    expect(within(item).queryByRole('button', { name: /Modifier/ })).toBeNull()
    await userEvent.click(within(item).getByRole('button', { name: /Retirer/ }))
    expect(removed).toBe(true)
  })
})

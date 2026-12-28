// The plan calendar: emojis per day, the day's session in full, tick off, move, delete.
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { CoachPlan } from '../api/coach'
import { clearLoadCache } from '../hooks/useLoad'
import { fakeBackend } from '../test/fakeBackend'
import PlanCalendar from './PlanCalendar'

const plan: CoachPlan = {
  id: 5,
  coach: 'training',
  week_start: '2026-12-14',
  summary: 'Semaine 0',
  status: 'accepted',
  sessions: [
    {
      day: '2026-12-16',
      kind: 'run',
      title: 'Course Z2',
      duration_min: 45,
      intensity: '136–151 bpm',
      details: 'Cadence 160–164 ppm.',
      why: 'Base aérobie',
      workout: {
        warmup: null,
        blocks: [
          {
            repeats: 1,
            work: { duration_s: 1800, distance_m: null, pace: 'easy' },
            recovery: null,
          },
        ],
        cooldown: null,
      },
    },
    {
      day: '2026-12-17',
      kind: 'strength',
      title: 'Renfo B',
      duration_min: 40,
      intensity: '',
      details: '',
      why: 'Ischios',
      travel: 'Avec une serviette.',
      exercises: [
        { name: 'Hip thrust', sets: 4, reps: 10, duration_s: null, weight_kg: null, rest_s: 60 },
        {
          name: 'Chaise murale (wall sit)',
          sets: 3,
          reps: null,
          duration_s: 45,
          weight_kg: null,
          rest_s: 60,
        },
      ],
    },
  ],
}

function mount(extra: Record<string, unknown> = {}) {
  const fetchMock = fakeBackend({
    'GET /api/coach/plans/range': { plans: [plan], pace_targets: {} },
    ...extra,
  })
  render(<PlanCalendar today="2026-12-16" />)
  return fetchMock
}

const bodyOf = (fetchMock: ReturnType<typeof fakeBackend>, method: string) =>
  JSON.parse(
    String(fetchMock.mock.calls.find(([, init]) => init?.method === method)?.[1]?.body ?? 'null'),
  )

beforeEach(() => {
  clearLoadCache()
  // The sessions are dated mid-December 2026: freeze the clock (Date only, so waits still
  // work) or "Envoyer sur ma Garmin" disappears once those days are in the past.
  vi.useFakeTimers({ toFake: ['Date'], now: new Date('2026-12-16T09:00:00Z') })
})
afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

describe('PlanCalendar', () => {
  it('asks for the whole month grid and shows today’s session', async () => {
    const fetchMock = mount()
    expect(await screen.findByRole('article', { name: 'Course Z2' })).toBeInTheDocument()
    // December 2026 starts on a Tuesday: the grid runs from Monday 30 Nov to Sunday 3 Jan.
    expect(String(fetchMock.mock.calls[0]?.[0])).toContain('start=2026-11-30&end=2027-01-03')
    expect(screen.getByRole('button', { name: /17 décembre : Renfo B/ })).toHaveTextContent('🏋️')
    expect(screen.getByRole('link', { name: 'Exporter .ics' })).toHaveAttribute(
      'href',
      '/api/coach/plans/calendar.ics',
    )
  })

  it('opens a day with its exercises, the travel variant and the watch button', async () => {
    mount()
    fireEvent.click(await screen.findByRole('button', { name: /17 décembre/ }))
    const detail = await screen.findByRole('article', { name: 'Renfo B' })
    expect(within(detail).getByText('Hip thrust : 4 × 10')).toBeInTheDocument()
    expect(within(detail).getByText('Chaise murale (wall sit) : 3 × 45 s')).toBeInTheDocument()
    expect(within(detail).getByText(/Version déplacement : Avec une serviette/)).toBeInTheDocument()
    expect(within(detail).getByRole('button', { name: 'Envoyer sur ma Garmin' })).toBeEnabled()
  })

  it('ticks a session off and reloads', async () => {
    const fetchMock = mount({ 'PATCH /api/coach/plans/5/sessions/0': plan })
    fireEvent.click(await screen.findByRole('button', { name: '✓ Marquer comme fait' }))
    await waitFor(() => expect(bodyOf(fetchMock, 'PATCH')).toEqual({ done: true }))
    await waitFor(() =>
      expect(fetchMock.mock.calls.filter(([url]) => String(url).includes('/range'))).toHaveLength(
        2,
      ),
    )
  })

  it('moves a session to another day', async () => {
    const fetchMock = mount({ 'PATCH /api/coach/plans/5/sessions/0': plan })
    fireEvent.click(await screen.findByRole('button', { name: 'Décaler' }))
    fireEvent.change(screen.getByLabelText('Nouveau jour'), { target: { value: '2026-12-19' } })
    fireEvent.click(screen.getByRole('button', { name: 'Déplacer' }))
    await waitFor(() => expect(bodyOf(fetchMock, 'PATCH')).toEqual({ day: '2026-12-19' }))
  })

  it('asks twice before deleting', async () => {
    const fetchMock = mount({ 'DELETE /api/coach/plans/5/sessions/0': plan })
    fireEvent.click(await screen.findByRole('button', { name: 'Supprimer' }))
    expect(fetchMock.mock.calls.some(([, init]) => init?.method === 'DELETE')).toBe(false)
    fireEvent.click(screen.getByRole('button', { name: 'Confirmer la suppression' }))
    await waitFor(() =>
      expect(fetchMock.mock.calls.some(([, init]) => init?.method === 'DELETE')).toBe(true),
    )
  })

  it('shows a Garmin refusal under the session', async () => {
    mount({
      'POST /api/coach/plans/5/sessions/0/garmin': new Response(
        JSON.stringify({ detail: 'Ce jour est passé.' }),
        { status: 409 },
      ),
    })
    fireEvent.click(await screen.findByRole('button', { name: 'Envoyer sur ma Garmin' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Ce jour est passé.')
  })

  it('goes to the next month', async () => {
    const fetchMock = mount()
    await screen.findByRole('article', { name: 'Course Z2' })
    fireEvent.click(screen.getByRole('button', { name: 'Mois suivant' }))
    await screen.findByText('janvier 2027')
    await waitFor(() =>
      expect(
        fetchMock.mock.calls.some(([url]) =>
          String(url).includes('start=2026-12-28&end=2027-01-31'),
        ),
      ).toBe(true),
    )
  })
})

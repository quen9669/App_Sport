// Unit tests for the records overview and the detail of one sport, against a fake backend.
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { RecordMetric, SportRecords } from '../api/records'
import { fakeBackend } from '../test/fakeBackend'
import RecordsPage from './RecordsPage'
import RecordsSportPage from './RecordsSportPage'

afterEach(() => {
  vi.unstubAllGlobals()
})

const entry = (day: string, value: number, rank: 1 | 2 | 3 | null, id: number | null = 7) => ({
  day,
  value,
  rank,
  activity_id: id,
})

const twenty: RecordMetric = {
  key: 'ride:1200',
  label: '20 min',
  kind: 'power',
  higher_is_better: true,
  group: null,
  headline: true,
  best: entry('2026-12-03', 271, 1),
  entries: [entry('2026-06-01', 240, 3, 5), entry('2026-12-03', 271, 1, 7)],
}

const overview: SportRecords[] = [
  { sport: 'ride', metrics: [{ ...twenty, entries: [] }] },
  { sport: 'run', metrics: [] },
  { sport: 'strength', metrics: [] },
  { sport: 'swim', metrics: [] },
  { sport: 'ski', metrics: [] },
]

describe('<RecordsPage />', () => {
  it('shows a card per sport with the record and its date', async () => {
    fakeBackend({ 'GET /api/records': overview })
    render(
      <MemoryRouter>
        <RecordsPage />
      </MemoryRouter>,
    )
    const ride = await screen.findByRole('region', { name: 'Vélo' })
    expect(within(ride).getByText('20 min')).toBeInTheDocument()
    expect(within(ride).getByText('271 W')).toBeInTheDocument()
    expect(within(ride).getByText('3 déc.')).toBeInTheDocument()
    expect(within(ride).getByRole('link', { name: 'Détail Vélo' })).toHaveAttribute(
      'href',
      '/records/ride',
    )
    expect(screen.getAllByText('Pas encore de record.')).toHaveLength(4)
  })

  it('says so when the records cannot be loaded', async () => {
    fakeBackend({})
    render(
      <MemoryRouter>
        <RecordsPage />
      </MemoryRouter>,
    )
    expect(await screen.findByRole('alert')).toHaveTextContent('Impossible de charger')
  })
})

describe('<RecordsSportPage />', () => {
  function open(path: string) {
    return render(
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/records" element={<p>overview</p>} />
          <Route path="/records/:sport" element={<RecordsSportPage />} />
        </Routes>
      </MemoryRouter>,
    )
  }

  it('shows the podium with medals and a link to the outing', async () => {
    fakeBackend({ 'GET /api/records/ride': { sport: 'ride', metrics: [twenty] } })
    open('/records/ride')
    const podium = await screen.findByRole('list', { name: 'Podium' })
    const rows = within(podium).getAllByRole('listitem')
    expect(rows[0]).toHaveTextContent('271 W')
    expect(rows[1]).toHaveTextContent('240 W')
    expect(within(rows[0]!).getByRole('link', { name: 'Voir la sortie' })).toHaveAttribute(
      'href',
      '/activites/7',
    )
  })

  it('changes the exercise and the measure in strength', async () => {
    const weight = (group: string, value: number): RecordMetric => ({
      ...twenty,
      key: `strength:${group}:weight`,
      label: 'Charge max',
      kind: 'weight',
      group,
      best: entry('2026-11-15', value, 1, null),
      entries: [entry('2026-11-01', value - 10, 2, null), entry('2026-11-15', value, 1, null)],
    })
    fakeBackend({
      'GET /api/records/strength': {
        sport: 'strength',
        metrics: [weight('Squat', 100), weight('Tractions', 20)],
      },
    })
    open('/records/strength')
    expect(await screen.findByText('Évolution : Squat')).toBeInTheDocument()
    await userEvent.selectOptions(screen.getByLabelText('Exercice'), 'Tractions')
    expect(screen.getByText('Évolution : Tractions')).toBeInTheDocument()
    expect(screen.getByRole('list', { name: 'Podium' })).toHaveTextContent('20 kg')
  })

  it('goes back to the overview for an unknown sport', () => {
    fakeBackend({})
    open('/records/golf')
    expect(screen.getByText('overview')).toBeInTheDocument()
  })
})

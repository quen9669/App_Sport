import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import ProgressSection from './ProgressSection'

vi.mock('./ProgressChart', () => ({ default: () => <div>graphique</div> }))

const point = (date: string, weight: number | null) => ({
  date,
  max_weight_kg: weight,
  e1rm_kg: weight,
  volume_kg: 0,
  reps: 10,
})

describe('ProgressSection', () => {
  it('opens on the latest exercise with its last load and a chart from two sessions', async () => {
    render(
      <ProgressSection
        progress={[
          { exercise: 'Leg extension', points: [point('2026-11-10', 40), point('2026-11-17', 50)] },
          { exercise: 'Tractions', points: [point('2026-11-12', null)] },
        ]}
      />,
    )
    expect(await screen.findByText('graphique')).toBeInTheDocument()
    expect(screen.getByText(/Dernière fois : 50 kg/)).toBeInTheDocument()

    await userEvent.selectOptions(screen.getByLabelText('Exercice'), 'Tractions')
    expect(screen.getByText(/dès deux séances avec une charge/)).toBeInTheDocument()
  })

  it('shows nothing without history', () => {
    const { container } = render(<ProgressSection progress={[]} />)
    expect(container).toBeEmptyDOMElement()
  })
})

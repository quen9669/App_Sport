import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import ExerciseDemo from './ExerciseDemo'

const base = {
  name: 'Leg curl',
  group: 'Jambes',
  bodyweight: false,
  last_reps: null,
  last_weight_kg: null,
}

describe('ExerciseDemo', () => {
  it('shows the tip and the two frames', () => {
    const { container } = render(
      <ExerciseDemo
        exercise={{ ...base, media: 'Seated_Leg_Curl', tip: 'Tu FLÉCHIS les genoux.' }}
      />,
    )
    expect(screen.getByText('Tu FLÉCHIS les genoux.')).toBeInTheDocument()
    expect(container.querySelectorAll('img')).toHaveLength(2)
  })

  it('renders nothing without images', () => {
    const { container } = render(<ExerciseDemo exercise={{ ...base, media: null, tip: null }} />)
    expect(container).toBeEmptyDOMElement()
  })
})

import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import MuscleMap from './MuscleMap'

describe('MuscleMap', () => {
  it('draws the front and the back', () => {
    const { container, getByRole } = render(
      <MuscleMap primary={['quadriceps']} secondary={['gluteal']} />,
    )
    expect(getByRole('img', { name: /vue de face et de dos/ })).toBeInTheDocument()
    expect(container.querySelectorAll('svg')).toHaveLength(2)
  })
})

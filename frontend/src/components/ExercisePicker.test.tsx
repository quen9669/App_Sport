import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import type { Exercise } from '../api/strength'
import { groupAlphabetically } from '../utils/exercises'
import ExercisePicker from './ExercisePicker'

const base = { bodyweight: false, tip: null, last_reps: null, last_weight_kg: null }
const exercises: Exercise[] = [
  { ...base, name: 'Tractions', group: 'Dos', media: 'Pullups' },
  { ...base, name: 'Squat', group: 'Jambes', media: 'Barbell_Squat' },
  { ...base, name: 'Fentes', group: 'Jambes', media: null },
  { ...base, name: 'Élévations', group: 'Jambes', media: null },
]

describe('ExercisePicker', () => {
  it('sorts each category A to Z (accents included)', () => {
    const jambes = groupAlphabetically(exercises).find(([name]) => name === 'Jambes')?.[1]
    expect(jambes?.map((e) => e.name)).toEqual(['Élévations', 'Fentes', 'Squat'])
  })

  it('shows the photo of the exercises of the chosen category', async () => {
    const chosen: string[] = []
    const { container } = render(
      <ExercisePicker exercises={exercises} value="" onChange={(name) => chosen.push(name)} />,
    )
    expect(container.querySelector('img')?.getAttribute('src')).toBe('/exercises/Pullups/0.webp')

    await userEvent.click(screen.getByRole('button', { name: 'Tractions' }))
    expect(chosen).toEqual(['Tractions'])
  })
})

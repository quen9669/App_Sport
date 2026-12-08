import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import type { Exercise } from '../api/strength'
import type { StrengthTemplate } from '../api/strengthTemplates'
import TemplateGuide from './TemplateGuide'

const squat: Exercise = {
  name: 'Squat',
  group: 'Jambes',
  bodyweight: false,
  media: null,
  tip: null,
  last_reps: null,
  last_weight_kg: null,
  guide: {
    focus: 'Descends doucement.',
    steps: [{ title: 'Descente · 3 s', text: 'Fesses en arrière.' }],
    do: ['Ventre serré'],
    avoid: [{ text: 'Dos arrondi', why: 'Le bas du dos encaisse.' }],
    advice: 'Descends plus bas pour mieux travailler les quadriceps.',
  },
}
const template: StrengthTemplate = {
  id: 1,
  name: 'Bas du corps',
  garmin: null,
  exercises: [{ name: 'Squat', sets: 4, reps: 8, duration_s: null, weight_kg: 80, rest_s: 120 }],
}
const progress = [
  {
    exercise: 'Squat',
    points: [
      { date: '2026-11-24', max_weight_kg: 75, e1rm_kg: null, volume_kg: 0, reps: 8 },
      { date: '2026-12-01', max_weight_kg: 77.5, e1rm_kg: null, volume_kg: 0, reps: 8 },
    ],
  },
]

describe('TemplateGuide', () => {
  it('shows the last loads, then the steps, the mistakes with their reason', async () => {
    render(<TemplateGuide template={template} exercises={[squat]} progress={progress} />)
    expect(screen.getByText('77,5 kg')).toBeInTheDocument() // last session
    expect(screen.getByText('77,5 kg, ou 79,5 si c’était facile')).toBeInTheDocument()
    expect(screen.getByText('Descente · 3 s')).toBeInTheDocument() // "À faire" is open first

    await userEvent.click(screen.getByRole('button', { name: /À éviter/ }))
    expect(screen.getByText('Dos arrondi')).toBeInTheDocument()
    expect(screen.getByText('Le bas du dos encaisse.')).toBeInTheDocument()
  })

  it('only offers the load curve when an exercise has no guide yet', () => {
    const bare = { ...squat, guide: null }
    render(<TemplateGuide template={template} exercises={[bare]} progress={[]} />)
    expect(screen.queryByRole('button', { name: /À faire/ })).toBeNull()
    expect(screen.getByRole('button', { name: /Poids/ })).toBeInTheDocument()
    expect(screen.getByText('Pas encore de charge notée pour cet exercice.')).toBeInTheDocument()
  })
})

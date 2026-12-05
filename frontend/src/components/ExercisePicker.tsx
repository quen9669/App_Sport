// Pick an exercise by category (legs, back...), listed in alphabetical order,
// each with its photo so a beginner can recognise the machine or movement.
import { useMemo, useState } from 'react'

import type { Exercise } from '../api/strength'
import { groupAlphabetically } from '../utils/exercises'

interface Props {
  exercises: Exercise[]
  value: string
  onChange: (name: string) => void
}

export default function ExercisePicker({ exercises, value, onChange }: Props) {
  const groups = useMemo(() => groupAlphabetically(exercises), [exercises])
  const ofValue = exercises.find((exercise) => exercise.name === value)?.group
  const [chosen, setChosen] = useState<string | null>(null)
  const group = chosen ?? ofValue ?? groups[0]?.[0]
  const items = groups.find(([name]) => name === group)?.[1] ?? []

  return (
    <div className="exercise-picker">
      <div className="segmented exercise-picker__groups" role="group" aria-label="Catégorie">
        {groups.map(([name]) => (
          <button
            key={name}
            type="button"
            className="secondary"
            aria-pressed={name === group}
            onClick={() => setChosen(name)}
          >
            {name}
          </button>
        ))}
      </div>
      <ul className="exercise-picker__list" aria-label={`Exercices : ${group ?? ''}`}>
        {items.map((exercise) => (
          <li key={exercise.name}>
            <button
              type="button"
              className="exercise-picker__item"
              aria-pressed={exercise.name === value}
              onClick={() => onChange(exercise.name)}
            >
              {exercise.media ? (
                <img
                  src={`/exercises/${encodeURIComponent(exercise.media)}/0.webp`}
                  alt=""
                  width="56"
                  height="56"
                  loading="lazy"
                />
              ) : (
                <span className="exercise-picker__noimg" aria-hidden="true" />
              )}
              <span>{exercise.name}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}

// Edit a saved gym session: rename the exercise of each set (photo next to it),
// fix reps and weight, remove a set. Saved with PUT, which replaces the whole session.
// Choosing an exercise also applies it to the following sets that had the same
// name (one choice fixes a whole block), like when filling in a watch session.
import { useState } from 'react'

import { errorText } from '../api/http'
import {
  updateStrengthSession,
  type Exercise,
  type StrengthSessionDetail,
  type StrengthSetInput,
} from '../api/strength'
import { rangeError, STRENGTH_BOUNDS } from '../utils/bounds'
import { assignFrom } from '../utils/strengthDraft'
import ExercisePicker from './ExercisePicker'
import ExerciseThumb from './ExerciseThumb'

interface Props {
  session: StrengthSessionDetail
  exercises: Exercise[]
  onSaved: () => void
  onCancel: () => void
}

const num = (value: string) => Number(value.replace(',', '.'))

export default function SessionEditor({ session, exercises, onSaved, onCancel }: Props) {
  const [sets, setSets] = useState<StrengthSetInput[]>(() =>
    session.sets.map(({ set_number: _ignored, ...rest }) => rest),
  )
  const [error, setError] = useState<string | null>(null)

  const change = (index: number, patch: Partial<StrengthSetInput>) =>
    setSets(sets.map((set, i) => (i === index ? { ...set, ...patch } : set)))

  async function save() {
    for (const [i, set] of sets.entries()) {
      const problem =
        (set.exercise.trim() ? null : `Choisis l’exercice de la série ${i + 1}`) ??
        rangeError(set.reps, STRENGTH_BOUNDS.reps, 'répétitions') ??
        (set.weight_kg === null ? null : rangeError(set.weight_kg, STRENGTH_BOUNDS.weight_kg, 'kg'))
      if (problem) return setError(problem)
    }
    if (sets.length === 0) return setError('Il faut au moins une série')
    try {
      await updateStrengthSession(session.id, {
        performed_at: session.performed_at,
        activity_id: session.activity_id ?? undefined,
        duration_min: session.duration_min,
        notes: session.notes,
        sets,
      })
      onSaved()
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <section className="card" aria-labelledby="edit-title">
      <h2 id="edit-title">Modifier la séance</h2>
      <ol className="set-list set-list--edit">
        {sets.map((set, i) => (
          <li key={i}>
            <div className="set-edit">
              <ExerciseThumb exercises={exercises} name={set.exercise} />
              <details>
                <summary>
                  <strong>{set.exercise || 'Choisir l’exercice…'}</strong>
                </summary>
                <ExercisePicker
                  exercises={exercises}
                  value={set.exercise}
                  onChange={(name) =>
                    setSets(
                      assignFrom(
                        sets.map((s) => s.exercise),
                        i,
                        name,
                      ).map((exercise, k) => ({ ...sets[k]!, exercise })),
                    )
                  }
                />
              </details>
              <label>
                Rép.
                <input
                  inputMode="numeric"
                  value={set.reps}
                  aria-label={`Répétitions série ${i + 1}`}
                  onChange={(e) => change(i, { reps: num(e.target.value) })}
                />
              </label>
              <label>
                Kg
                <input
                  inputMode="decimal"
                  value={set.weight_kg ?? ''}
                  aria-label={`Charge série ${i + 1}`}
                  onChange={(e) =>
                    change(i, { weight_kg: e.target.value.trim() ? num(e.target.value) : null })
                  }
                />
              </label>
              <button
                type="button"
                className="secondary"
                aria-label={`Retirer la série ${i + 1}`}
                onClick={() => setSets(sets.filter((_, k) => k !== i))}
              >
                ×
              </button>
            </div>
          </li>
        ))}
      </ol>
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
      <div className="actions">
        <button type="button" onClick={() => void save()}>
          Enregistrer
        </button>
        <button type="button" className="secondary" onClick={onCancel}>
          Annuler
        </button>
      </div>
    </section>
  )
}

// Fill in a past watch session: Garmin already recorded each set (reps and
// weight), so FRANKS only names the exercise of each one. Choosing an exercise
// for a set also applies it to the following sets that are still unnamed (or
// that had the same exercise), so a 4-set block takes one choice.
import { useState } from 'react'

import { errorText } from '../api/http'
import {
  createStrengthSession,
  type Exercise,
  type GarminSet,
  type UnloggedActivity,
} from '../api/strength'
import { formatDateTime } from '../utils/format'
import { assignFrom } from '../utils/strengthDraft'

interface Props {
  activity: UnloggedActivity
  sets: GarminSet[]
  exercises: Exercise[]
  onSaved: () => void
  onCancel: () => void
}

export default function GarminSetsForm({ activity, sets, exercises, onSaved, onCancel }: Props) {
  const [names, setNames] = useState<string[]>(() => sets.map(() => ''))
  const [error, setError] = useState<string | null>(null)

  async function save() {
    const missing = names.findIndex((name) => !name)
    if (missing >= 0) return setError(`Choisis l’exercice de la série ${missing + 1}`)
    try {
      await createStrengthSession({
        performed_at: activity.start_time,
        activity_id: activity.id,
        duration_min: Math.min(Math.max(activity.duration_min, 1), 300),
        notes: null,
        sets: sets.map((set, i) => ({
          exercise: names[i] ?? '',
          reps: set.reps,
          weight_kg: set.weight_kg,
          rpe: null,
          duration_s: set.duration_s,
          rest_s: set.rest_s,
        })),
      })
      onSaved()
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <section className="card" aria-labelledby="garmin-sets-title">
      <h2 id="garmin-sets-title">Séance du {formatDateTime(activity.start_time)}</h2>
      <p className="hint">
        Ta montre a noté {sets.length} séries. Dis-moi quel exercice correspond à chacune.
      </p>
      <ol className="set-list">
        {sets.map((set, i) => (
          <li key={i}>
            <label>
              Série {i + 1} :{' '}
              {set.weight_kg === null
                ? `${set.reps} rép.`
                : `${set.reps} × ${String(set.weight_kg).replace('.', ',')} kg`}
              <select
                value={names[i]}
                onChange={(event) => setNames(assignFrom(names, i, event.target.value))}
              >
                <option value="">Choisir…</option>
                {exercises.map((exercise) => (
                  <option key={exercise.name} value={exercise.name}>
                    {exercise.name}
                  </option>
                ))}
              </select>
            </label>
          </li>
        ))}
      </ol>
      {error && <p role="alert">{error}</p>}
      <div className="actions">
        <button type="button" onClick={() => void save()}>
          Enregistrer la séance
        </button>
        <button type="button" className="secondary" onClick={onCancel}>
          Annuler
        </button>
      </div>
    </section>
  )
}

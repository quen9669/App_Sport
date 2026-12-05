// "Progression" card on the Muscu page: pick an exercise, see how its load grew
// and a hint of the next step (beat the last heaviest set by a little).
import { lazy, Suspense, useState } from 'react'

import { type ExerciseProgress } from '../api/strength'
import { formatNumber } from '../utils/format'

const ProgressChart = lazy(() => import('./ProgressChart'))

/** A simple rule of thumb for the next session: +2 kg once every set felt easy, else the same load. */
export function nextStep(progress: ExerciseProgress): string | null {
  const last = progress.points.at(-1)
  if (!last || last.max_weight_kg === null) return null
  const weight = formatNumber(last.max_weight_kg)
  return `Dernière fois : ${weight} kg. Si tu as fini toutes tes séries sans forcer, essaie +2 kg à la prochaine ; sinon refais ${weight} kg.`
}

export default function ProgressSection({ progress }: { progress: ExerciseProgress[] }) {
  const [chosen, setChosen] = useState<string | null>(null)
  if (progress.length === 0) return null
  const current = progress.find((row) => row.exercise === chosen) ?? progress[0]!
  const weighted = current.points.filter((point) => point.max_weight_kg !== null)
  const tip = nextStep(current)

  return (
    <section className="card" aria-labelledby="progress-title">
      <h2 id="progress-title">Progression</h2>
      <label>
        Exercice
        <select value={current.exercise} onChange={(event) => setChosen(event.target.value)}>
          {progress.map((row) => (
            <option key={row.exercise} value={row.exercise}>
              {row.exercise}
            </option>
          ))}
        </select>
      </label>
      {weighted.length > 1 ? (
        <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
          <ProgressChart points={current.points} />
        </Suspense>
      ) : (
        <p className="hint">Le graphique apparaît dès deux séances avec une charge.</p>
      )}
      {tip && <p className="hint">{tip}</p>}
    </section>
  )
}

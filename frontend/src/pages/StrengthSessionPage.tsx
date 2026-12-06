// Detail of one gym session: key numbers, the muscles worked (front and back
// drawings), the muscles of each exercise, and every set with its rest.
import { lazy, Suspense, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'

import { fetchExercises, fetchStrengthSession } from '../api/strength'
import ExerciseThumb from '../components/ExerciseThumb'
import SessionEditor from '../components/SessionEditor'
import { ApiError } from '../api/http'
import { useLoad } from '../hooks/useLoad'
import { formatDateTime, formatNumber } from '../utils/format'
import { muscleNames } from '../utils/muscles'

const MuscleMap = lazy(() => import('../components/MuscleMap'))

const mmss = (seconds: number | null | undefined) =>
  seconds ? `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}` : ''

export default function StrengthSessionPage() {
  const id = Number(useParams().id)
  const { data: session, error, reload } = useLoad(() => fetchStrengthSession(id), [id])
  // The photos are a bonus: if the catalogue cannot load, the page still works.
  const { data: catalogue } = useLoad(() => fetchExercises().catch(() => []))
  const exercises = catalogue ?? []
  // "?modifier=1" (link from the Muscu list) opens the editor straight away.
  const [params] = useSearchParams()
  const [editing, setEditing] = useState(params.get('modifier') === '1')

  if (error) {
    const missing = error instanceof ApiError && error.status === 404
    return (
      <>
        <p className="field-error" role="alert">
          {missing ? 'Cette séance n’existe pas.' : 'Impossible de charger la séance.'}
        </p>
        <Link to="/muscu">Retour à la musculation</Link>
      </>
    )
  }
  if (!session) return <p className="hint">Chargement…</p>

  const worked = session.sets.reduce((sum, set) => sum + (set.duration_s ?? 0), 0)
  const stats: [string, string | null][] = [
    ['Temps total', session.duration_min !== null ? `${session.duration_min} min` : null],
    ['Temps d’entraînement', worked > 0 ? mmss(worked) : null],
    [
      'FC moyenne',
      session.average_heartrate !== null ? `${Math.round(session.average_heartrate)} bpm` : null,
    ],
    ['Séries', String(session.sets.length)],
    ['Volume', `${formatNumber(session.volume_kg, 0)} kg`],
  ]
  const hasMuscles = session.primary_muscles.length + session.secondary_muscles.length > 0

  return (
    <>
      <h1>Séance de musculation</h1>
      <p className="subtitle">{formatDateTime(session.performed_at)}</p>

      {editing ? (
        <SessionEditor
          session={session}
          exercises={exercises}
          onCancel={() => setEditing(false)}
          onSaved={() => {
            setEditing(false)
            reload()
          }}
        />
      ) : (
        <p>
          <button type="button" onClick={() => setEditing(true)}>
            Modifier les exercices
          </button>
        </p>
      )}

      <dl className="stats">
        {stats
          .filter(([, value]) => value !== null)
          .map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
      </dl>

      {hasMuscles && (
        <section className="card" aria-labelledby="muscles-title">
          <h2 id="muscles-title">Muscles travaillés</h2>
          <Suspense fallback={<p className="hint">Chargement…</p>}>
            <MuscleMap primary={session.primary_muscles} secondary={session.secondary_muscles} />
          </Suspense>
          <ul className="goal-list">
            {session.exercises.map((exercise) => (
              <li key={exercise.exercise}>
                <div>
                  <ExerciseThumb exercises={exercises} name={exercise.exercise} />
                  <strong>{exercise.exercise}</strong>
                  <span className="hint"> · {exercise.sets} séries</span>
                  <div className="hint">
                    {exercise.primary.length > 0
                      ? `Principal : ${muscleNames(exercise.primary)}`
                      : 'Muscles inconnus pour cet exercice'}
                    {exercise.secondary.length > 0 &&
                      ` · Secondaire : ${muscleNames(exercise.secondary)}`}
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section className="card" aria-labelledby="sets-title">
        <h2 id="sets-title">Séries</h2>
        <div className="table-scroll">
          <table className="activity-table">
            <thead>
              <tr>
                <th>Série</th>
                <th>Exercice</th>
                <th className="num">Durée</th>
                <th className="num">Repos</th>
                <th className="num">Répétitions</th>
                <th className="num">Poids</th>
                <th className="num">Volume</th>
              </tr>
            </thead>
            <tbody>
              {session.sets.map((set, index) => (
                <tr key={index}>
                  <td>{index + 1}</td>
                  <td>
                    <ExerciseThumb exercises={exercises} name={set.exercise} /> {set.exercise}
                  </td>
                  <td className="num">{mmss(set.duration_s)}</td>
                  <td className="num">{mmss(set.rest_s)}</td>
                  <td className="num">{set.reps}</td>
                  <td className="num">
                    {set.weight_kg === null ? '' : `${formatNumber(set.weight_kg)} kg`}
                  </td>
                  <td className="num">
                    {set.weight_kg === null
                      ? ''
                      : `${formatNumber(set.reps * set.weight_kg, 0)} kg`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <p>
        <Link to="/muscu">Retour à la musculation</Link>
      </p>
    </>
  )
}

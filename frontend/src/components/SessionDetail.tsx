// One session of the accepted plan, in full: what to do (details, exercises, steps,
// "version déplacement") and what FRANKS can do with it: send it to the watch (runs, gym,
// mobility), tick it off, move it to another day, delete it.
import { useState } from 'react'

import { changeSession, type CoachPlan, deleteSession } from '../api/coach'
import { type PaceTargets, exerciseLine, workoutLines } from '../utils/workout'
import { KINDS } from '../utils/planKinds'
import RunGarminActions from './RunGarminActions'

interface Props {
  plan: CoachPlan
  index: number
  paceTargets: PaceTargets
  /** Something changed (the backend may have moved the session to another week): reload. */
  onChange: () => void
}

export default function SessionDetail({ plan, index, paceTargets, onChange }: Props) {
  const session = plan.sessions[index]
  const [moving, setMoving] = useState(false)
  const [newDay, setNewDay] = useState(session?.day ?? '')
  const [confirmDelete, setConfirmDelete] = useState(false)
  const [error, setError] = useState<string | null>(null)
  if (!session) return null
  const kind = KINDS[session.kind]

  async function run(action: () => Promise<unknown>) {
    setError(null)
    try {
      await action()
      setMoving(false)
      setConfirmDelete(false)
      onChange()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Action impossible.')
    }
  }

  return (
    <article className="session-detail" aria-label={session.title}>
      <h3>
        <span aria-hidden="true">{kind.emoji} </span>
        {session.title}
        <span className="visually-hidden"> ({kind.label})</span>
        {session.done && <span className="garmin-sent"> · ✓ Fait</span>}
      </h3>
      <p className="hint">
        {[session.duration_min > 0 ? `${session.duration_min} min` : '', session.intensity]
          .filter(Boolean)
          .join(' · ')}
      </p>
      {session.why && <p>{session.why}</p>}
      {session.details && <p className="plan-details session-text">{session.details}</p>}
      {session.workout && (
        <ol className="workout-steps" aria-label={`Étapes : ${session.title}`}>
          {workoutLines(session.workout, paceTargets).map((line, i) => (
            <li key={i}>{line}</li>
          ))}
        </ol>
      )}
      {!!session.exercises?.length && (
        <ul className="workout-steps" aria-label={`Exercices : ${session.title}`}>
          {session.exercises.map((exercise, i) => (
            <li key={i}>{exerciseLine(exercise)}</li>
          ))}
        </ul>
      )}
      {session.travel && <p className="hint">Version déplacement : {session.travel}</p>}

      <RunGarminActions plan={plan} index={index} onPlanChange={onChange} />

      <div className="garmin-actions">
        <button
          type="button"
          className="secondary"
          onClick={() => run(() => changeSession(plan.id, index, { done: !session.done }))}
        >
          {session.done ? 'Annuler « fait »' : '✓ Marquer comme fait'}
        </button>
        <button type="button" className="secondary" onClick={() => setMoving(!moving)}>
          Décaler
        </button>
        {confirmDelete ? (
          <>
            <button type="button" onClick={() => run(() => deleteSession(plan.id, index))}>
              Confirmer la suppression
            </button>
            <button type="button" className="secondary" onClick={() => setConfirmDelete(false)}>
              Garder
            </button>
          </>
        ) : (
          <button type="button" className="secondary" onClick={() => setConfirmDelete(true)}>
            Supprimer
          </button>
        )}
      </div>
      {moving && (
        <div className="garmin-actions">
          <label>
            Nouveau jour
            <input type="date" value={newDay} onChange={(e) => setNewDay(e.target.value)} />
          </label>
          <button
            type="button"
            disabled={!newDay || newDay === session.day}
            onClick={() => run(() => changeSession(plan.id, index, { day: newDay }))}
          >
            Déplacer
          </button>
        </div>
      )}
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
    </article>
  )
}

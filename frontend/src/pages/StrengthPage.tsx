// "Muscu" page: type a strength session at the gym, set by set, then save it.
// Designed for a phone between two sets: big buttons, last load pre-filled,
// "Répéter la série" in one tap, and nothing lost if the app is closed.
import { useEffect, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { errorText } from '../api/http'
import {
  createStrengthSession,
  deleteStrengthSession,
  fetchExercises,
  fetchGarminSets,
  fetchProgress,
  fetchStrengthSessions,
  fetchUnlogged,
  type GarminSet,
  type UnloggedActivity,
} from '../api/strength'
import ExerciseThumb from '../components/ExerciseThumb'
import ExerciseDemo from '../components/ExerciseDemo'
import ExercisePicker from '../components/ExercisePicker'
import GarminSetsForm from '../components/GarminSetsForm'
import NextSessionCard from '../components/NextSessionCard'
import ProgressSection from '../components/ProgressSection'
import StrengthTemplates from '../components/StrengthTemplates'
import { useLoad } from '../hooks/useLoad'
import { rangeError, STRENGTH_BOUNDS } from '../utils/bounds'
import { formatDateTime } from '../utils/format'
import {
  addSet,
  defaultsFor,
  elapsedMinutes,
  loadDraft,
  removeSet,
  repeatLast,
  saveDraft,
  summarize,
  updateSet,
  type Draft,
} from '../utils/strengthDraft'

const OTHER = '__other__' // value of the "Autre exercice…" choice

const parse = (value: string) => Number(value.replace(',', '.'))

export default function StrengthPage() {
  const {
    data,
    error: loadError,
    reload,
  } = useLoad(() =>
    Promise.all([fetchExercises(), fetchStrengthSessions(), fetchUnlogged(), fetchProgress()]),
  )
  const [exercises, sessions, unlogged, progress] = data ?? [[], [], [], []]
  // useState(function): read localStorage once, on the first render only.
  const [draft, setDraft] = useState<Draft | null>(() => loadDraft())
  const [choice, setChoice] = useState('')
  const [customName, setCustomName] = useState('')
  const [reps, setReps] = useState('')
  const [weight, setWeight] = useState('')
  const [rpe, setRpe] = useState('')
  const [duration, setDuration] = useState('') // empty = time since the first set
  const [notes, setNotes] = useState('')
  const [actionError, setError] = useState<string | null>(null)
  const [message, setMessage] = useState<string | null>(null)
  // A watch session whose sets Garmin recorded: only the exercise names are missing.
  const [fromWatch, setFromWatch] = useState<{
    activity: UnloggedActivity
    sets: GarminSet[]
  } | null>(null)

  // Keep the browser copy of the draft in sync with every change.
  useEffect(() => saveDraft(draft), [draft])

  const error = actionError ?? (loadError ? errorText(loadError) : null)
  const exerciseName = choice === OTHER ? customName.trim() : choice

  function pick(value: string) {
    setChoice(value)
    if (value && value !== OTHER) {
      const defaults = defaultsFor(value, draft, exercises)
      setReps(defaults.reps)
      setWeight(defaults.weight)
    }
  }

  function add(event: FormEvent) {
    event.preventDefault()
    const repsValue = parse(reps)
    const weightValue = weight.trim() ? parse(weight) : null
    const rpeValue = rpe.trim() ? parse(rpe) : null
    const problem =
      (exerciseName ? null : 'Choisis un exercice') ??
      rangeError(repsValue, STRENGTH_BOUNDS.reps, 'répétitions') ??
      (weightValue === null ? null : rangeError(weightValue, STRENGTH_BOUNDS.weight_kg, 'kg')) ??
      (rpeValue === null ? null : rangeError(rpeValue, STRENGTH_BOUNDS.rpe)) ??
      ((draft?.sets.length ?? 0) >= STRENGTH_BOUNDS.max_sets ? 'Séance trop longue' : null)
    setError(problem)
    setMessage(null)
    if (problem) return
    setDraft(
      addSet(draft, {
        exercise: exerciseName,
        reps: repsValue,
        weight_kg: weightValue,
        rpe: rpeValue,
      }),
    )
  }

  // Fill in a past watch session: same form, linked to the activity (counted once).
  async function detail(activity: UnloggedActivity) {
    setError(null)
    try {
      const sets = await fetchGarminSets(activity.id)
      if (sets.length > 0) {
        setFromWatch({ activity, sets })
        window.scrollTo({ top: 0 }) // the form opens at the top of the page
        return
      }
    } catch {
      // Garmin unreachable or nothing recorded: type the sets by hand instead.
    }
    setDraft({
      startedAt: activity.start_time,
      activityId: activity.id,
      durationMin: Math.min(Math.max(activity.duration_min, 1), 300),
      sets: [],
    })
    setMessage(null)
    window.scrollTo({ top: 0 })
  }

  async function finish() {
    if (!draft) return
    if (draft.sets.length === 0) return setError('Ajoute au moins une série')
    const minutes = duration.trim() ? parse(duration) : elapsedMinutes(draft)
    const problem = rangeError(minutes, STRENGTH_BOUNDS.duration_min, 'min')
    // A set corrected in place can be out of bounds: check them all before sending.
    const setProblem = draft.sets
      .map(
        (set, i) =>
          rangeError(set.reps, STRENGTH_BOUNDS.reps, `répétitions (série ${i + 1})`) ??
          (set.weight_kg === null
            ? null
            : rangeError(set.weight_kg, STRENGTH_BOUNDS.weight_kg, `kg (série ${i + 1})`)),
      )
      .find((message) => message !== null)
    setError(problem ?? setProblem ?? null)
    if (problem ?? setProblem) return
    try {
      await createStrengthSession({
        performed_at: draft.startedAt,
        activity_id: draft.activityId,
        duration_min: Math.round(minutes),
        notes: notes.trim() || null,
        sets: draft.sets,
      })
      setDraft(null)
      setDuration('')
      setNotes('')
      setMessage('Séance enregistrée. Bravo !')
      reload()
    } catch (err) {
      setError(errorText(err))
    }
  }

  async function remove(id: number) {
    try {
      await deleteStrengthSession(id)
      reload()
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <>
      <h1>Musculation</h1>
      <p className="subtitle">Note tes séries pendant la séance</p>

      {fromWatch && (
        <GarminSetsForm
          {...fromWatch}
          exercises={exercises}
          onCancel={() => setFromWatch(null)}
          onSaved={() => {
            setFromWatch(null)
            setMessage('Séance enregistrée. Bravo !')
            reload()
          }}
        />
      )}

      <section className="card" aria-labelledby="set-form-title">
        <h2 id="set-form-title">
          {draft?.activityId !== undefined
            ? `Séance du ${formatDateTime(draft.startedAt)}`
            : draft
              ? 'Séance en cours'
              : 'Nouvelle séance'}
        </h2>
        <form className="form" onSubmit={add}>
          <fieldset className="exercise-field">
            <legend>Exercice</legend>
            <ExercisePicker exercises={exercises} value={choice} onChange={(name) => pick(name)} />
            <button
              type="button"
              className="secondary"
              aria-pressed={choice === OTHER}
              onClick={() => pick(OTHER)}
            >
              Autre exercice…
            </button>
          </fieldset>
          <ExerciseDemo exercise={exercises.find((e) => e.name === choice)} />
          {choice === OTHER && (
            <label>
              Nom de l’exercice
              <input
                value={customName}
                maxLength={64}
                onChange={(event) => setCustomName(event.target.value)}
              />
            </label>
          )}
          <div className="form form--inline">
            <label>
              Répétitions
              <input inputMode="numeric" value={reps} onChange={(e) => setReps(e.target.value)} />
            </label>
            <label>
              Charge (kg)
              <input
                inputMode="decimal"
                placeholder="poids du corps"
                value={weight}
                onChange={(e) => setWeight(e.target.value)}
              />
            </label>
            <label>
              Effort (1 à 10)
              <input inputMode="numeric" value={rpe} onChange={(e) => setRpe(e.target.value)} />
            </label>
          </div>
          <div className="actions">
            <button type="submit">Ajouter la série</button>
            {draft && (
              <button
                type="button"
                className="secondary"
                onClick={() => setDraft(repeatLast(draft))}
              >
                Répéter la série
              </button>
            )}
          </div>
        </form>

        {error && (
          <p className="field-error" role="alert">
            {error}
          </p>
        )}
        {message && <p role="status">{message}</p>}

        {draft && (
          <>
            <h3>
              {draft.sets.length} série{draft.sets.length > 1 ? 's' : ''}
            </h3>
            <ol className="set-list set-list--edit">
              {draft.sets.map((set, index) => (
                <li key={index}>
                  <div className="set-edit">
                    <strong>{set.exercise}</strong>
                    {/* Reps and load can be corrected in place (typos happen between two sets). */}
                    <label>
                      Rép.
                      <input
                        inputMode="numeric"
                        value={set.reps}
                        aria-label={`Répétitions série ${index + 1}`}
                        onChange={(e) =>
                          setDraft(updateSet(draft, index, { reps: parse(e.target.value) }))
                        }
                      />
                    </label>
                    <label>
                      Kg
                      <input
                        inputMode="decimal"
                        value={set.weight_kg ?? ''}
                        aria-label={`Charge série ${index + 1}`}
                        onChange={(e) =>
                          setDraft(
                            updateSet(draft, index, {
                              weight_kg: e.target.value.trim() ? parse(e.target.value) : null,
                            }),
                          )
                        }
                      />
                    </label>
                    {set.rpe !== null && <span className="hint">effort {set.rpe}</span>}
                    <button
                      type="button"
                      className="secondary"
                      aria-label={`Retirer la série ${index + 1}`}
                      onClick={() => setDraft(removeSet(draft, index))}
                    >
                      ×
                    </button>
                  </div>
                </li>
              ))}
            </ol>
            <div className="form form--inline">
              <label>
                Durée (min)
                <input
                  inputMode="numeric"
                  placeholder={String(elapsedMinutes(draft))}
                  value={duration}
                  onChange={(event) => setDuration(event.target.value)}
                />
              </label>
              <label>
                Notes
                <input value={notes} maxLength={2000} onChange={(e) => setNotes(e.target.value)} />
              </label>
            </div>
            <div className="actions">
              <button type="button" onClick={() => void finish()}>
                Terminer la séance
              </button>
              <button type="button" className="secondary" onClick={() => setDraft(null)}>
                Abandonner
              </button>
            </div>
          </>
        )}
      </section>

      {unlogged.length > 0 && (
        <section className="card" aria-labelledby="unlogged-title">
          <h2 id="unlogged-title">Séances de la montre à détailler</h2>
          <p className="hint">
            Quels exercices as-tu faits ? Ajoute-les pour suivre ta progression.
          </p>
          <ul className="goal-list">
            {unlogged.map((activity) => (
              <li key={activity.id}>
                <div>
                  <strong>{formatDateTime(activity.start_time)}</strong>
                  <span className="hint">
                    {' '}
                    · {activity.name} · {activity.duration_min} min
                  </span>
                </div>
                <button
                  type="button"
                  disabled={draft !== null}
                  aria-label={`Ajouter les exercices de la séance du ${formatDateTime(activity.start_time)}`}
                  onClick={() => void detail(activity)}
                >
                  Ajouter les exercices
                </button>
              </li>
            ))}
          </ul>
        </section>
      )}

      <StrengthTemplates exercises={exercises} progress={progress} />

      <NextSessionCard />

      <ProgressSection progress={progress} />

      <section className="card" aria-labelledby="recent-title">
        <h2 id="recent-title">Dernières séances</h2>
        {sessions.length === 0 ? (
          <p className="hint">Aucune séance enregistrée pour l’instant.</p>
        ) : (
          <ul className="goal-list">
            {sessions.map((session) => (
              <li key={session.id}>
                <div>
                  <strong>{formatDateTime(session.performed_at)}</strong>
                  {session.duration_min !== null && (
                    <span className="hint"> · {session.duration_min} min</span>
                  )}
                  <Link to={`/muscu/${session.id}`}> Voir le détail</Link>
                  {' · '}
                  <Link to={`/muscu/${session.id}?modifier=1`}>Modifier</Link>
                  {/* Collapsed by default: the list stays short, details are one tap away. */}
                  <details>
                    <summary className="hint">
                      {session.sets.length} séries ·{' '}
                      {[...new Set(session.sets.map((set) => set.exercise))].join(', ')}
                    </summary>
                    <div className="thumb-row">
                      {[...new Set(session.sets.map((set) => set.exercise))].map((name) => (
                        <ExerciseThumb key={name} exercises={exercises} name={name} />
                      ))}
                    </div>
                    {summarize(session.sets).map((line) => (
                      <div key={line} className="hint">
                        {line}
                      </div>
                    ))}
                  </details>
                </div>
                <button
                  type="button"
                  className="secondary"
                  aria-label={`Supprimer la séance du ${formatDateTime(session.performed_at)}`}
                  onClick={() => void remove(session.id)}
                >
                  Supprimer
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  )
}

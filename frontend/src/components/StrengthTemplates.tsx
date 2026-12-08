// "Séances types": lists of exercises (sets, reps, starting load, rest) that FRANKS builds
// here and sends to his Garmin watch. On the watch each exercise shows its real movement
// name and its load (editable there); he presses the lap button to go to the next one.
import { useState } from 'react'

import { errorText } from '../api/http'
import type { Exercise, ExerciseProgress } from '../api/strength'
import {
  createTemplate,
  deleteTemplate,
  fetchTemplates,
  removeTemplateFromGarmin,
  sendTemplateToGarmin,
  updateTemplate,
  type StrengthTemplate,
  type TemplateExercise,
} from '../api/strengthTemplates'
import ExerciseDemo from './ExerciseDemo'
import ExerciseThumb from './ExerciseThumb'
import TemplateGuide from './TemplateGuide'
import { useLoad } from '../hooks/useLoad'
import { rangeError, TEMPLATE_BOUNDS } from '../utils/bounds'
import { formatShortDate, todayIso } from '../utils/format'

const number = (value: string) => Number(value.replace(',', '.'))

/** What a row shows while it is edited: everything as text, parsed on save. */
interface Row {
  name: string
  sets: string
  timed: boolean // true: seconds instead of reps (plank, carry)
  amount: string // reps, or seconds
  weight: string
  rest: string
}

const toRow = (item: TemplateExercise): Row => ({
  name: item.name,
  sets: String(item.sets),
  timed: item.duration_s !== null,
  amount: String(item.duration_s ?? item.reps ?? ''),
  weight: item.weight_kg === null ? '' : String(item.weight_kg),
  rest: String(item.rest_s),
})

const EMPTY_ROW: Row = { name: '', sets: '3', timed: false, amount: '10', weight: '', rest: '90' }

/** The row as the API wants it, or a French message saying what is wrong. */
function fromRow(row: Row, position: number): TemplateExercise | string {
  const label = `Exercice ${position + 1}`
  const amount = number(row.amount)
  const weight = row.weight.trim() ? number(row.weight) : null
  const problem =
    (row.name ? null : `${label} : choisis un exercice`) ??
    rangeError(number(row.sets), TEMPLATE_BOUNDS.sets, 'séries') ??
    (row.timed
      ? rangeError(amount, TEMPLATE_BOUNDS.duration_s, 's')
      : rangeError(amount, TEMPLATE_BOUNDS.reps, 'répétitions')) ??
    (weight === null ? null : rangeError(weight, TEMPLATE_BOUNDS.weight_kg, 'kg')) ??
    rangeError(number(row.rest), TEMPLATE_BOUNDS.rest_s, 's de repos')
  if (problem) return problem.startsWith('Exercice') ? problem : `${label} : ${problem}`
  return {
    name: row.name,
    sets: number(row.sets),
    reps: row.timed ? null : amount,
    duration_s: row.timed ? amount : null,
    weight_kg: weight,
    rest_s: number(row.rest),
  }
}

function describe(item: TemplateExercise): string {
  const amount = item.duration_s !== null ? `${item.duration_s} s` : `${item.reps}`
  const load = item.weight_kg === null ? '' : ` à ${item.weight_kg} kg`
  return `${item.name} : ${item.sets} × ${amount}${load}`
}

function Editor({
  template,
  exercises,
  onSaved,
  onCancel,
}: {
  template: StrengthTemplate | null
  exercises: Exercise[]
  onSaved: () => void
  onCancel: () => void
}) {
  const [name, setName] = useState(template?.name ?? '')
  const [rows, setRows] = useState<Row[]>(template ? template.exercises.map(toRow) : [EMPTY_ROW])
  const [error, setError] = useState<string | null>(null)
  // Only catalogue exercises: each one is mapped to a Garmin movement.
  const groups = [
    ...new Set(exercises.filter((e) => e.group !== 'Mes exercices').map((e) => e.group)),
  ]

  const change = (index: number, patch: Partial<Row>) =>
    setRows(rows.map((row, i) => (i === index ? { ...row, ...patch } : row)))
  const move = (index: number, by: -1 | 1) => {
    const next = [...rows]
    const [row] = next.splice(index, 1)
    next.splice(index + by, 0, row as Row)
    setRows(next)
  }

  async function save() {
    const items = rows.map(fromRow)
    const problem = items.find((item): item is string => typeof item === 'string')
    const failure = name.trim() ? problem : 'Donne un nom à la séance'
    setError(failure ?? null)
    if (failure) return
    const data = { name: name.trim(), exercises: items as TemplateExercise[] }
    try {
      if (template) await updateTemplate(template.id, data)
      else await createTemplate(data)
      onSaved()
    } catch (err) {
      setError(errorText(err))
    }
  }

  return (
    <div className="form">
      <label>
        Nom de la séance
        <input value={name} maxLength={80} onChange={(e) => setName(e.target.value)} />
      </label>
      {rows.map((row, index) => (
        <fieldset key={index} className="template-row">
          <legend>Exercice {index + 1}</legend>
          <select
            aria-label={`Exercice ${index + 1}`}
            value={row.name}
            onChange={(e) => change(index, { name: e.target.value })}
          >
            <option value="">Choisis…</option>
            {groups.map((group) => (
              <optgroup key={group} label={group}>
                {exercises
                  .filter((e) => e.group === group)
                  .map((e) => (
                    <option key={e.name}>{e.name}</option>
                  ))}
              </optgroup>
            ))}
          </select>
          <ExerciseDemo exercise={exercises.find((e) => e.name === row.name)} />
          <div className="form form--inline">
            <label>
              Séries
              <input
                inputMode="numeric"
                value={row.sets}
                onChange={(e) => change(index, { sets: e.target.value })}
              />
            </label>
            <label>
              {row.timed ? 'Secondes' : 'Répétitions'}
              <input
                inputMode="numeric"
                value={row.amount}
                onChange={(e) => change(index, { amount: e.target.value })}
              />
            </label>
            <label>
              Charge (kg)
              <input
                inputMode="decimal"
                placeholder="corps"
                value={row.weight}
                onChange={(e) => change(index, { weight: e.target.value })}
              />
            </label>
            <label>
              Repos (s)
              <input
                inputMode="numeric"
                value={row.rest}
                onChange={(e) => change(index, { rest: e.target.value })}
              />
            </label>
          </div>
          <div className="actions">
            <label className="checkbox">
              <input
                type="checkbox"
                checked={row.timed}
                onChange={(e) => change(index, { timed: e.target.checked })}
              />{' '}
              Exercice au temps
            </label>
            <button
              type="button"
              className="secondary"
              disabled={index === 0}
              aria-label={`Monter l’exercice ${index + 1}`}
              onClick={() => move(index, -1)}
            >
              ↑
            </button>
            <button
              type="button"
              className="secondary"
              disabled={index === rows.length - 1}
              aria-label={`Descendre l’exercice ${index + 1}`}
              onClick={() => move(index, 1)}
            >
              ↓
            </button>
            <button
              type="button"
              className="secondary"
              disabled={rows.length === 1}
              aria-label={`Retirer l’exercice ${index + 1}`}
              onClick={() => setRows(rows.filter((_, i) => i !== index))}
            >
              ×
            </button>
          </div>
        </fieldset>
      ))}
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
      <div className="actions">
        <button
          type="button"
          className="secondary"
          disabled={rows.length >= TEMPLATE_BOUNDS.max_exercises}
          onClick={() => setRows([...rows, EMPTY_ROW])}
        >
          Ajouter un exercice
        </button>
        <button type="button" onClick={() => void save()}>
          Enregistrer
        </button>
        <button type="button" className="secondary" onClick={onCancel}>
          Annuler
        </button>
      </div>
    </div>
  )
}

export default function StrengthTemplates({
  exercises,
  progress,
}: {
  exercises: Exercise[]
  progress: ExerciseProgress[]
}) {
  const { data, error: loadError, reload } = useLoad(fetchTemplates)
  const templates = data ?? []
  // null = nothing edited; 'new' = a blank template; else the template being edited.
  const [editing, setEditing] = useState<StrengthTemplate | 'new' | null>(null)
  const [days, setDays] = useState<Record<number, string>>({})
  const [guideOf, setGuideOf] = useState<number | null>(null) // template whose guide is open
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function run(action: () => Promise<unknown>) {
    setBusy(true)
    setError(null)
    try {
      await action()
      reload()
    } catch (err) {
      setError(errorText(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="card" aria-labelledby="templates-title">
      <h2 id="templates-title">Mes séances types</h2>
      <p className="hint">
        Envoie une séance sur ta montre : chaque exercice s’affiche avec son nom, sa charge (à
        corriger sur la montre) et son repos indicatif. Tu passes à l’exercice suivant avec le
        bouton de la montre.
      </p>
      {(error ?? (loadError ? errorText(loadError) : null)) && (
        <p className="field-error" role="alert">
          {error ?? errorText(loadError)}
        </p>
      )}
      {editing ? (
        <Editor
          template={editing === 'new' ? null : editing}
          exercises={exercises}
          onCancel={() => setEditing(null)}
          onSaved={() => {
            setEditing(null)
            reload()
          }}
        />
      ) : (
        <>
          <ul className="goal-list">
            {templates.map((template) => (
              <li key={template.id}>
                <div>
                  <strong>{template.name}</strong>
                  <details>
                    <summary className="hint">{template.exercises.length} exercices</summary>
                    {template.exercises.map((item, i) => (
                      <div key={i} className="hint">
                        <ExerciseThumb exercises={exercises} name={item.name} /> {describe(item)}
                      </div>
                    ))}
                  </details>
                  <div className="garmin-actions">
                    <button
                      type="button"
                      className="secondary"
                      aria-expanded={guideOf === template.id}
                      aria-label={`Guide de ${template.name}`}
                      onClick={() => setGuideOf(guideOf === template.id ? null : template.id)}
                    >
                      {guideOf === template.id ? 'Masquer le guide' : 'Voir le guide'}
                    </button>
                    {template.garmin ? (
                      <>
                        <span className="garmin-sent">
                          ⌚ Sur ta Garmin le {formatShortDate(template.garmin.day)}
                        </span>
                        <button
                          type="button"
                          className="secondary"
                          disabled={busy}
                          aria-label={`Retirer ${template.name} de ma Garmin`}
                          onClick={() => void run(() => removeTemplateFromGarmin(template.id))}
                        >
                          Retirer de ma Garmin
                        </button>
                      </>
                    ) : (
                      <>
                        <label>
                          Jour{' '}
                          <input
                            type="date"
                            min={todayIso()}
                            aria-label={`Jour de ${template.name}`}
                            value={days[template.id] ?? todayIso()}
                            onChange={(e) => setDays({ ...days, [template.id]: e.target.value })}
                          />
                        </label>
                        <button
                          type="button"
                          disabled={busy}
                          aria-label={`Envoyer ${template.name} sur ma Garmin`}
                          onClick={() =>
                            void run(() =>
                              sendTemplateToGarmin(template.id, days[template.id] ?? todayIso()),
                            )
                          }
                        >
                          {busy ? 'Envoi…' : 'Envoyer sur ma Garmin'}
                        </button>
                        <button
                          type="button"
                          className="secondary"
                          aria-label={`Modifier ${template.name}`}
                          onClick={() => setEditing(template)}
                        >
                          Modifier
                        </button>
                        <button
                          type="button"
                          className="secondary"
                          aria-label={`Supprimer ${template.name}`}
                          onClick={() => void run(() => deleteTemplate(template.id))}
                        >
                          Supprimer
                        </button>
                      </>
                    )}
                  </div>
                  {guideOf === template.id && (
                    <TemplateGuide template={template} exercises={exercises} progress={progress} />
                  )}
                </div>
              </li>
            ))}
          </ul>
          <div className="actions">
            <button type="button" className="secondary" onClick={() => setEditing('new')}>
              Nouvelle séance type
            </button>
          </div>
        </>
      )}
    </section>
  )
}

// "Guide de séance": one card per exercise of a template, read on the phone at the gym
// (the watch cannot show animations for custom workouts). Top to bottom: photos, the one
// thing to remember, your loads, then three buttons: how to do it (✓), what to avoid (✕,
// with the reason) and the load curve.
import { lazy, Suspense, useState } from 'react'

import type { Exercise, ExerciseProgress } from '../api/strength'
import type { StrengthTemplate, TemplateExercise } from '../api/strengthTemplates'
import { formatNumber, formatShortDate } from '../utils/format'
import ExerciseDemo from './ExerciseDemo'

const WeightSpark = lazy(() => import('./WeightSpark'))

type Tab = 'do' | 'avoid' | 'weight'

function target(item: TemplateExercise): string {
  const amount = item.duration_s !== null ? `${item.duration_s} s` : `${item.reps} reps`
  const load = item.weight_kg === null ? 'poids du corps' : `${item.weight_kg} kg`
  return `${item.sets} × ${amount} · ${load} · repos ${item.rest_s} s`
}

/** The last loads, always visible: what you lifted before and what to try today (+2 kg rule). */
function LoadChips({ points }: { points: ExerciseProgress['points'] }) {
  const last = points.at(-1)
  if (!last) return <p className="hint">Pas encore de charge notée pour cet exercice.</p>
  const kg = last.max_weight_kg as number
  const before = points.at(-2)
  return (
    <div className="guide-loads__chips">
      <span className="guide-chip guide-chip--now">
        <small>{formatShortDate(last.date)}</small>
        {formatNumber(kg)} kg
      </span>
      {before && (
        <span className="guide-chip">
          <small>{formatShortDate(before.date)}</small>
          {formatNumber(before.max_weight_kg as number)} kg
        </span>
      )}
      <span className="guide-chip guide-chip--try">
        <small>Aujourd’hui</small>
        {formatNumber(kg)} kg, ou {formatNumber(kg + 2)} si c’était facile
      </span>
    </div>
  )
}

function GuideCard({
  item,
  index,
  exercise,
  progress,
}: {
  item: TemplateExercise
  index: number
  exercise: Exercise | undefined
  progress: ExerciseProgress | undefined
}) {
  const guide = exercise?.guide
  const [tab, setTab] = useState<Tab>(guide ? 'do' : 'weight')
  const points = (progress?.points ?? []).filter((p) => p.max_weight_kg !== null)
  const tabs: [Tab, string][] = [
    ...(guide
      ? ([
          ['do', '✓ À faire'],
          ['avoid', '✕ À éviter'],
        ] as [Tab, string][])
      : []),
    ['weight', '⚖ Poids'],
  ]

  return (
    <li className={`guide-card${guide ? ' guide-card--guided' : ''}`}>
      <header className="guide-card__head">
        <span className="guide-card__num" aria-hidden="true">
          {index + 1}
        </span>
        <div>
          <h3>{item.name}</h3>
          <p className="guide-card__target">{target(item)}</p>
        </div>
      </header>
      <div className="guide-card__body">
        <ExerciseDemo exercise={exercise} />
        <div className="guide-card__notes">
          {guide && (
            <p className="guide-card__focus">
              <strong>À retenir</strong> {guide.focus}
            </p>
          )}
          <LoadChips points={points} />
          <div className="guide-tabs" role="group" aria-label={`Détails : ${item.name}`}>
            {tabs.map(([key, label]) => (
              <button
                key={key}
                type="button"
                className={`guide-tab guide-tab--${key}`}
                aria-pressed={tab === key}
                onClick={() => setTab(key)}
              >
                {label}
              </button>
            ))}
          </div>
          {guide && tab === 'do' && (
            <div className="guide-panel">
              <ol className="guide-steps">
                {guide.steps.map((step) => (
                  <li key={step.title}>
                    <b>{step.title}</b>
                    <span>{step.text}</span>
                  </li>
                ))}
              </ol>
              <ul className="guide-list guide-list--do">
                {guide.do.map((line) => (
                  <li key={line}>{line}</li>
                ))}
              </ul>
              {guide.advice && <p className="guide-advice">{guide.advice}</p>}
            </div>
          )}
          {guide && tab === 'avoid' && (
            <ul className="guide-panel guide-mistakes">
              {guide.avoid.map((mistake) => (
                <li key={mistake.text}>
                  <b>{mistake.text}</b>
                  <span>{mistake.why}</span>
                </li>
              ))}
            </ul>
          )}
          {tab === 'weight' &&
            (points.length > 1 ? (
              <Suspense fallback={null}>
                <WeightSpark points={points.slice(-8)} />
              </Suspense>
            ) : (
              <p className="hint">La courbe apparaît dès deux séances avec une charge.</p>
            ))}
        </div>
      </div>
    </li>
  )
}

export default function TemplateGuide({
  template,
  exercises,
  progress,
}: {
  template: StrengthTemplate
  exercises: Exercise[]
  progress: ExerciseProgress[]
}) {
  return (
    <ol className="guide" aria-label={`Guide : ${template.name}`}>
      {template.exercises.map((item, index) => (
        <GuideCard
          key={index}
          item={item}
          index={index}
          exercise={exercises.find((e) => e.name === item.name)}
          progress={progress.find((row) => row.exercise === item.name)}
        />
      ))}
    </ol>
  )
}

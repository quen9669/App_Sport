// "Guide de séance": for each exercise of a template, the photos, the load to use and the
// coaching notes (focus, tempo, do, avoid). The watch cannot show animations for custom
// workouts, so this is what FRANKS reads on his phone between two sets.
import { lazy, Suspense } from 'react'

import type { Exercise, ExerciseProgress } from '../api/strength'
import type { StrengthTemplate, TemplateExercise } from '../api/strengthTemplates'
import { formatNumber, formatShortDate } from '../utils/format'
import ExerciseDemo from './ExerciseDemo'

const WeightSpark = lazy(() => import('./WeightSpark'))

function target(item: TemplateExercise): string {
  const amount = item.duration_s !== null ? `${item.duration_s} s` : `${item.reps} reps`
  const load = item.weight_kg === null ? 'poids du corps' : `${item.weight_kg} kg`
  return `${item.sets} × ${amount} · ${load} · repos ${item.rest_s} s`
}

/** Your last loads on this exercise, a curve, and what to try today (same +2 kg rule as Progression). */
function Loads({ progress }: { progress: ExerciseProgress | undefined }) {
  const points = (progress?.points ?? []).filter((p) => p.max_weight_kg !== null)
  const [last, before] = [points.at(-1), points.at(-2)]
  if (!last) return <p className="hint">Pas encore de charge notée pour cet exercice.</p>
  const kg = last.max_weight_kg as number
  return (
    <div className="guide-loads">
      <h4>Tes charges</h4>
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
      {points.length > 1 && (
        <Suspense fallback={null}>
          <WeightSpark points={points.slice(-8)} />
        </Suspense>
      )}
    </div>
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
      {template.exercises.map((item, index) => {
        const exercise = exercises.find((e) => e.name === item.name)
        const guide = exercise?.guide
        return (
          <li key={index} className={`guide-card${guide ? ' guide-card--guided' : ''}`}>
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
                <Loads progress={progress.find((row) => row.exercise === item.name)} />
                {guide && (
                  <>
                    <p className="guide-card__focus">
                      <strong>À retenir</strong> {guide.focus}
                    </p>
                    <p className="guide-card__tempo">⏱ {guide.tempo}</p>
                    <div className="guide-card__lists">
                      <div>
                        <h4>À faire</h4>
                        <ul className="guide-list guide-list--do">
                          {guide.do.map((line) => (
                            <li key={line}>{line}</li>
                          ))}
                        </ul>
                      </div>
                      <div>
                        <h4>À éviter</h4>
                        <ul className="guide-list guide-list--avoid">
                          {guide.avoid.map((line) => (
                            <li key={line}>{line}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          </li>
        )
      })}
    </ol>
  )
}

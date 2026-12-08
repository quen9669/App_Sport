// "Guide de séance": for each exercise of a template, the photos, the load to use and the
// coaching notes (focus, tempo, do, avoid). The watch cannot show animations for custom
// workouts, so this is what FRANKS reads on his phone between two sets.
import type { Exercise } from '../api/strength'
import type { StrengthTemplate, TemplateExercise } from '../api/strengthTemplates'
import ExerciseDemo from './ExerciseDemo'

function target(item: TemplateExercise): string {
  const amount = item.duration_s !== null ? `${item.duration_s} s` : `${item.reps} reps`
  const load = item.weight_kg === null ? 'poids du corps' : `${item.weight_kg} kg`
  return `${item.sets} × ${amount} · ${load} · repos ${item.rest_s} s`
}

export default function TemplateGuide({
  template,
  exercises,
}: {
  template: StrengthTemplate
  exercises: Exercise[]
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
              {guide && (
                <div className="guide-card__notes">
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
                </div>
              )}
            </div>
          </li>
        )
      })}
    </ol>
  )
}

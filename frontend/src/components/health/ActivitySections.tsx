// Santé tabs about training: load, intensity minutes, steps and floors.
import { lazy, Suspense } from 'react'
import { Link } from 'react-router-dom'
import {
  type HealthDay,
  type IntensityMinutes,
  type StepsAndFloors,
  type TrainingLoad,
} from '../../api/health'
import { CalcSource } from '../Governance'
import { formatNumber, formatShortDate } from '../../utils/format'
import { acwrLabel, mean } from '../../utils/health'
import { formatOrNull, MAX_SOURCE_NOTE } from './format'
import { GoalHint, Stat } from './shared'

// Loaded on demand: Recharts is only downloaded when a chart is shown.
const WeeklyBarChart = lazy(() => import('../WeeklyBarChart'))

export function LoadSection({ load }: { load: TrainingLoad }) {
  const { heart_rate: hr } = load
  return (
    <section className="card" aria-labelledby="load-title">
      <h2 id="load-title">Charge d’entraînement</h2>
      <dl className="stats">
        <Stat label="7 derniers jours" value={String(load.acute)} />
        <Stat label="Moyenne des 4 semaines avant" value={String(load.chronic)} />
        <Stat label="Ratio" value={formatOrNull(load.acwr, 2)} />
        {load.target !== null && <Stat label="Objectif par semaine" value={String(load.target)} />}
      </dl>
      <p>{acwrLabel(load.acwr)}</p>
      <CalcSource>
        Garmin et Strava (activités, FC) · TRIMP de Banister ; ratio aigu/chronique = 7 derniers
        jours ÷ moyenne des 4 semaines avant.
      </CalcSource>
      <p className="hint">
        Le ratio compare ta dernière semaine à tes habitudes. C’est un repère grossier, pas un
        diagnostic : écoute aussi tes sensations.
      </p>
      <p className="hint">
        {hr.max_hr && hr.resting_hr
          ? `Calcul avec ta FC (TRIMP) : max ${hr.max_hr} bpm${MAX_SOURCE_NOTE[hr.max_source ?? 'profile']}, repos ${hr.resting_hr} bpm${hr.resting_source === 'garmin' ? ' (Garmin)' : ''}.`
          : 'FC max ou de repos inconnue : la charge est estimée d’après la durée.'}{' '}
        {hr.max_source !== 'profile' && (
          <Link to="/profil">Renseigne ta FC max dans le profil.</Link>
        )}
      </p>
      <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
        <WeeklyBarChart
          weeks={load.weeks.map((week) => ({ date: week.monday, value: week.load }))}
          name="Charge"
          target={load.target}
        />
      </Suspense>
      {load.target === null && <GoalHint kind="Charge d’entraînement" />}
      <details>
        <summary>Voir le tableau</summary>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th scope="col">Semaine du</th>
                <th scope="col">Charge</th>
                <th scope="col">Séances</th>
                <th scope="col">Avec FC</th>
              </tr>
            </thead>
            <tbody>
              {[...load.weeks].reverse().map((week) => (
                <tr key={week.week}>
                  <td>{formatShortDate(week.monday)}</td>
                  <td>{week.load}</td>
                  <td>{week.sessions}</td>
                  <td>{week.with_heart_rate}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  )
}

export function IntensitySection({ intensity }: { intensity: IntensityMinutes }) {
  const current = intensity.weeks.at(-1)
  const hasData = intensity.weeks.some((week) => week.days > 0)
  return (
    <section className="card" aria-labelledby="intensity-title">
      <h2 id="intensity-title">Minutes d’intensité</h2>
      <dl className="stats">
        <Stat label="Cette semaine" value={current ? `${current.total} min` : null} />
        {intensity.target !== null && (
          <Stat label="Objectif par semaine" value={`${intensity.target} min`} />
        )}
      </dl>
      <p className="hint">
        Comptées par ta montre Garmin sur toute la journée : une minute intense compte double.
      </p>
      {hasData ? (
        <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
          <WeeklyBarChart
            weeks={intensity.weeks.map((week) => ({ date: week.monday, value: week.total }))}
            name="Minutes d’intensité"
            unit="min"
            target={intensity.target}
          />
        </Suspense>
      ) : (
        <p className="hint">Pas encore de minutes d’intensité : lance une synchro Garmin.</p>
      )}
      {intensity.target === null && <GoalHint kind="Minutes d’intensité (Garmin)" />}
      <details>
        <summary>Voir le tableau</summary>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th scope="col">Semaine du</th>
                <th scope="col">Total</th>
                <th scope="col">Modérées</th>
                <th scope="col">Intenses</th>
              </tr>
            </thead>
            <tbody>
              {[...intensity.weeks].reverse().map((week) => (
                <tr key={week.week}>
                  <td>{formatShortDate(week.monday)}</td>
                  <td>{week.days > 0 ? week.total : '–'}</td>
                  <td>{week.days > 0 ? week.moderate : '–'}</td>
                  <td>{week.days > 0 ? week.vigorous : '–'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  )
}

export function StepsSection({ steps, days }: { steps: StepsAndFloors; days: HealthDay[] }) {
  const current = steps.weeks.at(-1)
  const daily = days.filter((day) => day.steps !== null)
  const target = steps.steps_target
  return (
    <section className="card" aria-labelledby="steps-title">
      <h2 id="steps-title">Pas</h2>
      <dl className="stats">
        <Stat
          label="Moyenne par jour cette semaine"
          value={current?.steps_per_day != null ? formatNumber(current.steps_per_day, 0) : null}
        />
        <Stat
          label="Moyenne sur la période"
          value={formatOrNull(mean(daily.map((day) => day.steps)), 0)}
        />
        {target !== null && <Stat label="Objectif par jour" value={formatNumber(target, 0)} />}
      </dl>
      {daily.length > 0 ? (
        <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
          {/* One bar per day of the chosen period; the goal is a daily target. */}
          <WeeklyBarChart
            weeks={daily.map((day) => ({ date: day.day, value: day.steps ?? 0 }))}
            name="Pas"
            target={target}
          />
        </Suspense>
      ) : (
        <p className="hint">Pas encore de pas sur cette période : lance une synchro Garmin.</p>
      )}
      {target === null && <GoalHint kind="Pas par jour (Garmin)" />}
    </section>
  )
}

export function FloorsSection({ steps }: { steps: StepsAndFloors }) {
  const current = steps.weeks.at(-1)
  const hasFloors = steps.weeks.some((week) => week.floor_days > 0)
  const target = steps.floors_target
  return (
    <section className="card" aria-labelledby="floors-title">
      <h2 id="floors-title">Étages</h2>
      <dl className="stats">
        <Stat
          label="Montés cette semaine"
          value={current && current.floor_days > 0 ? String(current.floors_ascended) : null}
        />
        <Stat
          label="Descendus cette semaine"
          value={current && current.floor_days > 0 ? String(current.floors_descended) : null}
        />
        {target !== null && <Stat label="Objectif par semaine" value={`${target} étages`} />}
      </dl>
      <p className="hint">Comptés par ta montre : un étage correspond à environ 3 m de dénivelé.</p>
      {hasFloors ? (
        <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
          <WeeklyBarChart
            weeks={steps.weeks.map((week) => ({ date: week.monday, value: week.floors_ascended }))}
            name="Étages montés"
            unit="étages"
            target={target}
          />
        </Suspense>
      ) : (
        <p className="hint">Pas encore d’étages : lance une synchro Garmin.</p>
      )}
      {target === null && <GoalHint kind="Étages montés (Garmin)" />}
      <details>
        <summary>Voir le tableau</summary>
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th scope="col">Semaine du</th>
                <th scope="col">Pas par jour</th>
                <th scope="col">Étages montés</th>
                <th scope="col">Étages descendus</th>
              </tr>
            </thead>
            <tbody>
              {[...steps.weeks].reverse().map((week) => (
                <tr key={week.week}>
                  <td>{formatShortDate(week.monday)}</td>
                  <td>{week.steps_per_day !== null ? formatNumber(week.steps_per_day, 0) : '–'}</td>
                  <td>{week.floor_days > 0 ? week.floors_ascended : '–'}</td>
                  <td>{week.floor_days > 0 ? week.floors_descended : '–'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  )
}

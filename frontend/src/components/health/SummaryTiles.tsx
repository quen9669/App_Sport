// The Résumé tab: one tile per measure, each opening its tab.
import { Link } from 'react-router-dom'
import {
  type HealthDay,
  type IntensityMinutes,
  type StepsAndFloors,
  type TrainingLoad,
} from '../../api/health'
import { formatDuration, formatNumber } from '../../utils/format'
import { mean } from '../../utils/health'
import { formatOrNull, sleepHours } from './format'

/** The summary: one tile per measure, Garmin style, each opening its tab. */
export function SummaryTiles(props: {
  days: HealthDay[]
  load: TrainingLoad | null
  intensity: IntensityMinutes | null
  steps: StepsAndFloors | null
}) {
  const { days, load, intensity, steps } = props
  const pick = (getter: (day: HealthDay) => number | null) => days.map(getter)
  const sleep = mean(pick(sleepHours))
  const lastWeight = days.at(-1)
  const week = steps?.weeks.at(-1)
  const intensityWeek = intensity?.weeks.at(-1)
  return (
    // Links rather than a <dl>: each tile is a door to its tab.
    <nav className="tiles tiles--links" aria-label="Résumé santé">
      <SummaryTile
        to="/sante/sommeil"
        label="Sommeil moyen"
        value={sleep === null ? null : formatDuration(sleep * 3600)}
      />
      <SummaryTile
        to="/sante/recuperation"
        label="FC au repos"
        value={formatOrNull(mean(pick((d) => d.resting_hr)), 0)}
        unit="bpm"
      />
      <SummaryTile
        to="/sante/recuperation"
        label="HRV"
        value={formatOrNull(mean(pick((d) => d.hrv_ms)), 0)}
        unit="ms"
      />
      <SummaryTile
        to="/sante/recuperation"
        label="Charge 7 jours"
        value={load ? String(load.acute) : null}
      />
      <SummaryTile
        to="/sante/activite"
        label="Intensité cette semaine"
        value={intensityWeek && intensityWeek.days > 0 ? String(intensityWeek.total) : null}
        unit="min"
      />
      <SummaryTile
        to="/sante/activite"
        label="Pas par jour"
        value={week?.steps_per_day != null ? formatNumber(week.steps_per_day, 0) : null}
      />
      <SummaryTile
        to="/sante/activite"
        label="Étages cette semaine"
        value={week && week.floor_days > 0 ? String(week.floors_ascended) : null}
      />
      <SummaryTile
        to="/sante/poids"
        label="Poids"
        value={lastWeight?.weight_kg != null ? formatNumber(lastWeight.weight_kg) : null}
        unit="kg"
      />
    </nav>
  )
}

export function SummaryTile(props: {
  to: string
  label: string
  value: string | null
  unit?: string
}) {
  return (
    <Link to={props.to} className="tile">
      <span className="tile-label">{props.label}</span>
      <span className="tile-value">
        {props.value ?? '–'}
        {props.value !== null && props.unit && <span className="tile-unit"> {props.unit}</span>}
      </span>
    </Link>
  )
}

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

/** Last values of a series, for the mini chart of a tile. */
const tail = (values: (number | null)[], count = 8) => values.slice(-count)

/** The summary: one tile per measure with a mini chart, each opening its tab. */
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
        to="/sante/activite"
        label="Sommeil moyen"
        value={sleep === null ? null : formatDuration(sleep * 3600)}
        series={pick(sleepHours)}
        bars
      />
      <SummaryTile
        to="/sante/activite"
        label="FC au repos"
        value={formatOrNull(mean(pick((d) => d.resting_hr)), 0)}
        unit="bpm"
        series={pick((d) => d.resting_hr)}
      />
      <SummaryTile
        to="/sante/activite"
        label="HRV"
        value={formatOrNull(mean(pick((d) => d.hrv_ms)), 0)}
        unit="ms"
        series={pick((d) => d.hrv_ms)}
      />
      <SummaryTile
        to="/sante/activite"
        label="Charge 7 jours"
        value={load ? String(load.acute) : null}
        series={tail(load?.weeks.map((w) => w.load) ?? [])}
        bars
      />
      <SummaryTile
        to="/sante/activite"
        label="Intensité cette semaine"
        value={intensityWeek && intensityWeek.days > 0 ? String(intensityWeek.total) : null}
        unit="min"
        series={tail(intensity?.weeks.map((w) => w.total) ?? [])}
        bars
      />
      <SummaryTile
        to="/sante/activite"
        label="Pas par jour"
        value={week?.steps_per_day != null ? formatNumber(week.steps_per_day, 0) : null}
        series={pick((d) => d.steps)}
        bars
      />
      <SummaryTile
        to="/sante/activite"
        label="Étages cette semaine"
        value={week && week.floor_days > 0 ? String(week.floors_ascended) : null}
        series={tail(steps?.weeks.map((w) => w.floors_ascended) ?? [])}
        bars
      />
      <SummaryTile
        to="/sante/poids"
        label="Poids"
        value={lastWeight?.weight_kg != null ? formatNumber(lastWeight.weight_kg) : null}
        unit="kg"
        series={pick((d) => d.weight_kg)}
      />
    </nav>
  )
}

export function SummaryTile(props: {
  to: string
  label: string
  value: string | null
  unit?: string
  /** Values drawn as a mini chart under the number (nothing if fewer than 2). */
  series?: (number | null)[]
  /** Bars for totals (a day, a week), a line for a measure that drifts. */
  bars?: boolean
}) {
  return (
    <Link to={props.to} className="tile">
      <span className="tile-label">{props.label}</span>
      <span className="tile-value">
        {props.value ?? '–'}
        {props.value !== null && props.unit && <span className="tile-unit"> {props.unit}</span>}
      </span>
      {props.series && <Sparkline values={props.series} bars={props.bars} />}
    </Link>
  )
}

/**
 * A tiny chart with no axis: the exact number is already in the tile, the
 * drawing only shows the direction. Plain SVG, so no chart library is loaded
 * for the summary. Hidden from screen readers (the tile text says it all).
 */
function Sparkline({ values, bars }: { values: (number | null)[]; bars?: boolean }) {
  const known = values.filter((v): v is number => v !== null)
  if (known.length < 2) return null
  const min = bars ? 0 : Math.min(...known)
  const span = Math.max(...known) - min || 1
  // y: 2 (top) .. 26 (bottom) of a 100 x 28 box.
  const y = (v: number) => 26 - ((v - min) / span) * 24
  const step = 100 / values.length
  return (
    <svg className="sparkline" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true">
      {bars ? (
        values.map((v, i) =>
          v === null ? null : (
            <rect
              key={i}
              x={i * step + step * 0.15}
              width={step * 0.7}
              y={y(v)}
              height={26 - y(v) + 1}
              rx="1"
            />
          ),
        )
      ) : (
        <polyline
          fill="none"
          strokeWidth="2"
          vectorEffect="non-scaling-stroke"
          points={values
            .map((v, i) => (v === null ? null : `${i * step + step / 2},${y(v)}`))
            .filter(Boolean)
            .join(' ')}
        />
      )}
    </svg>
  )
}

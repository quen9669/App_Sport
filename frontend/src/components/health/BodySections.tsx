// Santé tabs about the body: sleep, recovery, weight and the day-by-day table.
import { Link } from 'react-router-dom'
import { type HealthDay, type HealthMetrics } from '../../api/health'
import { formatDuration, formatNumber, formatShortDate } from '../../utils/format'
import { formatClock, mean, regularityLabel, trendPoints } from '../../utils/health'
import { formatOrNull, sleepHours, withUnit } from './format'
import { Chart, Stat } from './shared'

export function SleepSection({ metrics }: { metrics: HealthMetrics }) {
  const days = metrics.days
  const pick = (getter: (day: HealthDay) => number | null) => days.map(getter)
  const sleepAverage = mean(pick(sleepHours))
  const bedtime = mean(pick((d) => d.bedtime_min))
  const wake = mean(pick((d) => d.wake_min))
  return (
    <section className="card" aria-labelledby="sleep-title">
      <h2 id="sleep-title">Sommeil</h2>
      <dl className="stats">
        <Stat
          label="Durée moyenne"
          value={sleepAverage === null ? null : formatDuration(sleepAverage * 3600)}
        />
        <Stat label="Score moyen" value={formatOrNull(mean(pick((d) => d.sleep_score)), 0)} />
        <Stat label="Coucher moyen" value={bedtime === null ? null : formatClock(bedtime)} />
        <Stat label="Lever moyen" value={wake === null ? null : formatClock(wake)} />
      </dl>
      <p className="hint">
        Horaires : coucher {regularityLabel(metrics.regularity.bedtime_sd_min)}
        {metrics.regularity.bedtime_sd_min !== null &&
          ` (± ${metrics.regularity.bedtime_sd_min} min)`}
        , lever {regularityLabel(metrics.regularity.wake_sd_min)}
        {metrics.regularity.wake_sd_min !== null && ` (± ${metrics.regularity.wake_sd_min} min)`},
        sur {metrics.regularity.nights} nuits.
      </p>
      <Chart points={trendPoints(days, sleepHours)} name="Sommeil" unit="h" digits={1} />
    </section>
  )
}

export function RecoverySection({ days }: { days: HealthDay[] }) {
  const pick = (getter: (day: HealthDay) => number | null) => days.map(getter)
  return (
    <section className="card" aria-labelledby="recovery-title">
      <h2 id="recovery-title">FC au repos et HRV</h2>
      <dl className="stats">
        <Stat label="FC repos moyenne" value={withUnit(mean(pick((d) => d.resting_hr)), 'bpm')} />
        <Stat label="HRV moyenne" value={withUnit(mean(pick((d) => d.hrv_ms)), 'ms')} />
      </dl>
      <h3>FC au repos</h3>
      <Chart points={trendPoints(days, (d) => d.resting_hr)} name="FC repos" unit="bpm" />
      <h3>HRV (variabilité cardiaque)</h3>
      <p className="hint">Plus haute que d’habitude : plutôt bien récupéré.</p>
      <Chart points={trendPoints(days, (d) => d.hrv_ms)} name="HRV" unit="ms" />
    </section>
  )
}

export function WeightSection({ days }: { days: HealthDay[] }) {
  const lastWeight = days.at(-1)
  return (
    <section className="card" aria-labelledby="weight-title">
      <h2 id="weight-title">Poids</h2>
      {lastWeight?.weight_kg != null && lastWeight.weight_measured_on ? (
        <>
          <dl className="stats">
            <Stat label="Dernier poids" value={`${formatNumber(lastWeight.weight_kg)} kg`} />
            <Stat label="Pesé le" value={formatShortDate(lastWeight.weight_measured_on)} />
          </dl>
          <p className="hint">Ce poids reste affiché jusqu’à ta prochaine pesée.</p>
          <Chart
            points={trendPoints(days, (d) => d.weight_kg)}
            name="Poids"
            unit="kg"
            digits={1}
            smooth={false}
          />
        </>
      ) : (
        <p className="hint">Aucune pesée pour l’instant (Garmin Connect ou saisie dans l’app).</p>
      )}
      <p className="hint">
        <Link to="/profil">Saisir une pesée dans mon profil</Link>
      </p>
    </section>
  )
}

/** Every day of the period, for the curious (and for screen readers). */
export function DaysTable({ days }: { days: HealthDay[] }) {
  if (days.length === 0) return null
  return (
    <details>
      <summary>Voir les valeurs jour par jour</summary>
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th scope="col">Jour</th>
              <th scope="col">Sommeil</th>
              <th scope="col">Score</th>
              <th scope="col">FC repos</th>
              <th scope="col">HRV</th>
              <th scope="col">Poids</th>
            </tr>
          </thead>
          <tbody>
            {[...days].reverse().map((day) => (
              <tr key={day.day}>
                <td>{formatShortDate(day.day)}</td>
                <td>{day.sleep_s === null ? '–' : formatDuration(day.sleep_s)}</td>
                <td>{day.sleep_score ?? '–'}</td>
                <td>{day.resting_hr ?? '–'}</td>
                <td>{formatOrNull(day.hrv_ms, 0) ?? '–'}</td>
                <td>{formatOrNull(day.weight_kg, 1) ?? '–'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  )
}

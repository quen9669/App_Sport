// Cards of the Course page: current form, predicted times, training paces.
import { type Race, type RaceForm } from '../../api/race'
import { CalcSource } from '../Governance'
import { formatPace, formatRaceTime, ZONE_HINTS, vdotText, ZONE_LABELS } from '../../utils/race'

export function FormCard({ form }: { form: RaceForm }) {
  return (
    <section className="card" aria-labelledby="form-title">
      <h2 id="form-title">Ta forme</h2>
      {form.status === 'ok' && form.vdot !== null && form.low !== null && form.high !== null ? (
        <>
          <dl className="stats">
            <div>
              <dt>VDOT</dt>
              <dd>{vdotText(form.vdot)}</dd>
            </div>
            <div>
              <dt>Fourchette</dt>
              <dd>
                {vdotText(form.low)} à {vdotText(form.high)}
              </dd>
            </div>
          </dl>
          <p className="hint">
            Le VDOT (Jack Daniels) résume ta forme en course à pied : plus il est haut, plus tu vas
            vite. Il est calculé sur tes meilleures sorties récentes, avec ta fréquence cardiaque
            quand elle est connue.
          </p>
          <CalcSource>
            Garmin et Strava (sorties de course des 120 derniers jours) · VDOT de Jack Daniels.
          </CalcSource>
        </>
      ) : (
        <p className="notice" role="status">
          {form.reason ?? 'Pas assez de données pour estimer ta forme.'} Aucun temps n’est affiché
          tant que les données manquent.
        </p>
      )}
    </section>
  )
}

export function PredictionsCard({ race }: { race: Race }) {
  return (
    <section className="card" aria-labelledby="predictions-title">
      <h2 id="predictions-title">Temps prédits</h2>
      <div className="table-scroll">
        <table className="activity-table" aria-label="Temps prédits">
          <thead>
            <tr>
              <th>Distance</th>
              <th className="num">Temps</th>
              <th className="num">Fourchette</th>
              <th className="num">Allure</th>
              <th className="num">Riegel</th>
            </tr>
          </thead>
          <tbody>
            {race.predictions.map((p) => (
              <tr key={p.label}>
                <td>{p.label}</td>
                <td className="num">
                  <strong>{formatRaceTime(p.time_s)}</strong>
                </td>
                <td className="num">
                  {formatRaceTime(p.fastest_s)} à {formatRaceTime(p.slowest_s)}
                </td>
                <td className="num">{formatPace(p.time_s / (p.distance_m / 1000))} /km</td>
                <td className="num">{formatRaceTime(p.riegel_s)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="hint">
        Temps possibles le jour J, bien préparé et à fond, sur un parcours plat. La colonne Riegel
        est un deuxième avis, calculé à partir du 5 km prédit : plus prudent sur les longues
        distances.
      </p>
    </section>
  )
}

export function ZonesCard({ race }: { race: Race }) {
  return (
    <section className="card" aria-labelledby="zones-title">
      <h2 id="zones-title">Allures d’entraînement</h2>
      <div className="table-scroll">
        <table className="activity-table" aria-label="Allures d’entraînement">
          <thead>
            <tr>
              <th>Zone</th>
              <th className="num">Allure (min/km)</th>
              <th>Pour quoi</th>
            </tr>
          </thead>
          <tbody>
            {race.zones.map((zone) => (
              <tr key={zone.key}>
                <td>{ZONE_LABELS[zone.key]}</td>
                <td className="num">
                  {zone.slow_s_per_km === zone.fast_s_per_km
                    ? formatPace(zone.fast_s_per_km)
                    : `${formatPace(zone.slow_s_per_km)} à ${formatPace(zone.fast_s_per_km)}`}
                </td>
                <td>{ZONE_HINTS[zone.key]}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}

// --- The target race --------------------------------------------------------------

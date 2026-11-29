// The runs behind the form estimate, each of which can be left out.
import { Link } from 'react-router-dom'
import { type RaceForm } from '../../api/race'
import { formatKm } from '../../utils/activity'
import { formatHeartRate, formatShortDate } from '../../utils/format'
import { formatRaceTime, vdotText } from '../../utils/race'

export function EffortsCard({
  form,
  onExclude,
}: {
  form: RaceForm
  onExclude: (activityId: number, excluded: boolean) => Promise<boolean>
}) {
  if (form.efforts.length === 0 && form.excluded.length === 0) return null
  return (
    <section className="card" aria-labelledby="efforts-title">
      <h2 id="efforts-title">Sorties utilisées</h2>
      <p className="hint">
        Sorties d’au moins 3 km des 120 derniers jours, peu vallonnées et à allure régulière. Une
        sortie compte deux fois moins au bout de 45 jours. En gras : celles qui font l’estimation. «
        FC » : estimée avec ta fréquence cardiaque ; « meilleur 5 km » : le passage le plus rapide
        d’une sortie plus longue.
      </p>
      {form.efforts.length > 0 && (
        <div className="table-scroll">
          <table className="activity-table" aria-label="Sorties utilisées">
            <thead>
              <tr>
                <th>Date</th>
                <th>Activité</th>
                <th className="num">Distance</th>
                <th className="num">Temps</th>
                <th className="num">
                  <abbr title="Fréquence cardiaque moyenne de la sortie (bpm)">FC moy.</abbr>
                </th>
                <th className="num">
                  <abbr title="Fréquence cardiaque maximale de la sortie (bpm)">FC max</abbr>
                </th>
                <th className="num">VDOT</th>
                <th>Méthode</th>
                <th>
                  <span className="visually-hidden">Action</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {form.efforts.map((effort) => (
                <tr key={effort.activity_id} className={effort.used ? 'row--used' : undefined}>
                  <td>{formatShortDate(effort.day)}</td>
                  <td className="name">
                    <Link to={`/activites/${effort.activity_id}`} title={effort.name}>
                      {effort.name || 'Course'}
                    </Link>
                  </td>
                  <td className="num">
                    {effort.segment
                      ? `meilleur ${formatKm(effort.distance_m)}`
                      : formatKm(effort.distance_m)}
                  </td>
                  <td className="num">{formatRaceTime(effort.time_s)}</td>
                  <td className="num">{formatHeartRate(effort.average_heartrate)}</td>
                  <td className="num">{formatHeartRate(effort.max_heartrate)}</td>
                  <td className="num">{vdotText(effort.vdot)}</td>
                  <td>{effort.method === 'heart_rate' ? 'FC' : 'Chrono'}</td>
                  <td>
                    <button
                      type="button"
                      className="secondary"
                      onClick={() => onExclude(effort.activity_id, true)}
                      aria-label={`Exclure ${effort.name || 'cette sortie'}`}
                    >
                      Exclure
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {form.excluded.length > 0 && (
        <>
          <h3>Sorties exclues</h3>
          <ul className="goal-list">
            {form.excluded.map((run) => (
              <li key={run.activity_id}>
                {formatShortDate(run.day)} · {run.name || 'Course'} · {formatKm(run.distance_m)}{' '}
                <button
                  type="button"
                  className="secondary"
                  onClick={() => onExclude(run.activity_id, false)}
                  aria-label={`Réintégrer ${run.name || 'cette sortie'}`}
                >
                  Réintégrer
                </button>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  )
}

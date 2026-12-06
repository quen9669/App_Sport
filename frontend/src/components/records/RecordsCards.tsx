// The overview: one card per sport, in its colour, with its headline records and the
// date of each (faded when old), and a link to the detail.
import { Link } from 'react-router-dom'

import type { RecordEntry, RecordKind, SportRecords } from '../../api/records'
import {
  formatRecordDate,
  formatRecordValue,
  metricTitle,
  recordAge,
  SPORT_INFO,
} from '../../utils/records'
import { MedalIcon, SportIcon } from '../icons'

export function SportCard({ records }: { records: SportRecords }) {
  const info = SPORT_INFO[records.sport]
  const shown = records.metrics.filter((metric) => metric.best)
  return (
    <section
      className="card record-card"
      style={{ ['--sport-color' as string]: info.color }}
      aria-label={info.label}
    >
      <h2>
        <SportIcon sport={records.sport} />
        <span>{info.label}</span>
        <Link
          to={`/records/${records.sport}`}
          className="record-detail-link"
          aria-label={`Détail ${info.label}`}
        >
          Détail <span aria-hidden="true">›</span>
        </Link>
      </h2>
      {shown.length === 0 ? (
        <p className="hint">Pas encore de record.</p>
      ) : (
        <ul className="record-rows">
          {shown.map((metric) => {
            const best = metric.best!
            return (
              <li key={metric.key}>
                <span className="record-name">{metricTitle(metric)}</span>
                <time
                  dateTime={best.day}
                  className={`record-date record-date--${recordAge(best.day)}`}
                >
                  {formatRecordDate(best.day)}
                </time>
                <b className="record-value">{formatRecordValue(metric.kind, best.value)}</b>
              </li>
            )
          })}
        </ul>
      )}
    </section>
  )
}

export function AgeLegend() {
  return (
    <p className="record-legend" aria-label="Âge des records">
      <span className="record-date--recent">● récent (moins de 3 mois)</span>
      <span className="record-date--mid">● 3 à 12 mois</span>
      <span className="record-date--old">● plus d’un an</span>
    </p>
  )
}

/** Gold, silver and bronze of a metric: value, date and a link to the outing. */
export function Podium({ entries, kind }: { entries: RecordEntry[]; kind: RecordKind }) {
  const medals = entries.filter((entry) => entry.rank !== null).sort((a, b) => a.rank! - b.rank!)
  if (medals.length === 0) return null
  return (
    <ol className="record-podium" aria-label="Podium">
      {medals.map((entry) => (
        <li key={`${entry.day}-${entry.rank}`}>
          <MedalIcon rank={entry.rank!} size={26} />
          <b>{formatRecordValue(kind, entry.value)}</b>
          <span className="record-date">{formatRecordDate(entry.day)}</span>
          {entry.activity_id !== null && (
            <Link to={`/activites/${entry.activity_id}`}>Voir la sortie</Link>
          )}
        </li>
      ))}
    </ol>
  )
}

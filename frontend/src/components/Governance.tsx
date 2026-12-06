// Governance made visible (SPT-11, référentiel R-23): how fresh each sync is (DE),
// whether the data is complete (DG), where each calculation comes from, and the
// colour legend of the app. Built only from the shared library's components.
import { BadgeLigne } from '@quen9669/lignes/ui'
import type { ReactNode } from 'react'

import { formatNumber } from '../utils/format'
import type { GarminStatus, StravaStatus, SyncLog } from '../api/system'

/** The scheduler runs every 3 h: a sync older than 6 h means one run was missed. */
const FRESH_HOURS = 6

type EtatSource = 'en_service' | 'degrade' | 'arrete'

/** Freshness of a source from the sync journal (newest first): state + short text. */
function freshness(logs: SyncLog[], source: string, now = Date.now()) {
  const own = logs.filter((log) => log.source === source)
  const last = own.find((log) => log.status === 'success' || log.status === 'partial')
  if (!last?.finished_at) return { etat: 'arrete' as EtatSource, text: 'jamais synchronisé' }
  const hours = Math.max(0, (now - new Date(last.finished_at).getTime()) / 3_600_000)
  const text =
    hours < 1
      ? 'il y a moins d’1 h'
      : hours < 48
        ? `il y a ${Math.floor(hours)} h`
        : `il y a ${Math.floor(hours / 24)} j`
  // A failed latest run is degraded even if an older one worked.
  const failed = own[0]?.status === 'failed'
  return { etat: (hours > FRESH_HOURS || failed ? 'degrade' : 'en_service') as EtatSource, text }
}

/** Where a number comes from: the source (DE) and the method, in one line. */
export function CalcSource({ children }: { children: ReactNode }) {
  return (
    <p className="hint governance-source">
      <BadgeLigne ligne="de">Source</BadgeLigne> {children}
    </p>
  )
}

interface Props {
  logs: SyncLog[]
  garmin: GarminStatus | null
  strava: StravaStatus | null
}

/** How many recent runs the dashboard looks at, per source. */
const RUNS_SHOWN = 30

/** The last runs of one source (newest first, still-running ones skipped) and their totals. */
function recentRuns(logs: SyncLog[], source: string) {
  const runs = logs.filter((log) => log.source === source && log.status !== 'running')
  const last = runs.slice(0, RUNS_SHOWN)
  return {
    runs: last,
    ok: last.filter((log) => log.status !== 'failed').length,
    rows: last.reduce((sum, log) => sum + log.items_created + log.items_updated, 0),
  }
}

export default function Governance({ logs, garmin, strava }: Props) {
  const sources = [
    { name: 'Garmin', source: 'garmin', on: garmin?.configured },
    { name: 'Strava', source: 'strava', on: strava?.connected },
  ]
    .filter((row) => row.on)
    .map((row) => ({ ...row, ...freshness(logs, row.source), ...recentRuns(logs, row.source) }))
  const complete =
    (garmin?.configured ? garmin.activity_history_complete : true) &&
    (strava?.connected ? strava.history_complete : true)
  // What FRANKS can do now: one short line per problem, nothing when all is fine.
  const todo = [
    ...sources
      .filter((row) => row.etat !== 'en_service')
      .map((row) => `Lance une synchronisation ${row.name} (ci-dessous).`),
    ...(complete ? [] : ['Laisse l’historique finir de s’importer : il avance à chaque synchro.']),
  ]
  return (
    <section className="card" aria-labelledby="governance-title">
      <h2 id="governance-title">Fraîcheur et qualité des données</h2>
      <ul className="data-tiles">
        {sources.map((row) => (
          <li key={row.source} className={`data-tile data-tile--${row.etat}`}>
            <span className="hint">{row.name}</span>
            <strong>{row.text === 'jamais synchronisé' ? 'Jamais' : row.text}</strong>
            <span className="hint">
              {row.runs.length > 0
                ? `${row.ok}/${row.runs.length} réussies · ${formatNumber(row.rows, 0)} lignes importées`
                : 'Aucune exécution'}
            </span>
            {/* One bar per run, oldest on the left: a red bar is a failed run. */}
            <div
              className="run-strip"
              role="img"
              aria-label={`${row.runs.length} dernières exécutions ${row.name}`}
            >
              {[...row.runs].reverse().map((log) => (
                <span key={log.id} className={`run-strip__bar run-strip__bar--${log.status}`} />
              ))}
            </div>
          </li>
        ))}
        <li className={`data-tile data-tile--${complete ? 'en_service' : 'degrade'}`}>
          <span className="hint">Historique</span>
          <strong>{complete ? 'Complet' : 'En cours'}</strong>
          <span className="hint">{complete ? 'Rien à faire' : 'Import en cours'}</span>
        </li>
      </ul>
      <p className="data-todo" role="status">
        {todo.length === 0 ? '✓ Rien à faire, tout est à jour.' : todo.join(' ')}
      </p>
    </section>
  )
}

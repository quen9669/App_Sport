// Governance made visible (SPT-11, référentiel R-23): how fresh each sync is (DE),
// whether the data is complete (DG), where each calculation comes from, and the
// colour legend of the app. Built only from the shared library's components.
import { BadgeLigne } from '@quen9669/lignes/ui'
import type { ReactNode } from 'react'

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

export default function Governance({ logs, garmin, strava }: Props) {
  const rows = [
    { name: 'Garmin', source: 'garmin', on: garmin?.configured },
    { name: 'Strava', source: 'strava', on: strava?.connected },
  ]
  const complete =
    (garmin?.configured ? garmin.activity_history_complete : true) &&
    (strava?.connected ? strava.history_complete : true)
  const fresh = rows
    .filter((row) => row.on)
    .map((row) => ({ ...row, ...freshness(logs, row.source) }))
  // What FRANKS can do now: one short line per problem, nothing when all is fine.
  const todo = [
    ...fresh
      .filter((row) => row.etat !== 'en_service')
      .map((row) => `Lance une synchronisation ${row.name} (ci-dessous).`),
    ...(complete ? [] : ['Laisse l’historique finir de s’importer : il avance à chaque synchro.']),
  ]
  return (
    <section className="card" aria-labelledby="governance-title">
      <h2 id="governance-title">Fraîcheur et qualité des données</h2>
      <ul className="data-tiles">
        {fresh.map((row) => (
          <li key={row.source} className={`data-tile data-tile--${row.etat}`}>
            <span className="hint">{row.name}</span>
            <strong>{row.text === 'jamais synchronisé' ? 'Jamais' : row.text}</strong>
            <span className="hint">{row.etat === 'en_service' ? 'À jour' : 'À rafraîchir'}</span>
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

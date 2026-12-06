// "Sources" page: connect Strava, sync Strava and Garmin, import files, see the sync journal.
import { useEffect, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router-dom'

import Governance from '../components/Governance'
import { errorText } from '../api/http'
import {
  disconnectStrava,
  fetchGarminStatus,
  fetchStravaStatus,
  fetchSyncLogs,
  importHealthFile,
  startGarminSync,
  startStravaSync,
  stravaConnectUrl,
  type ImportResult,
} from '../api/system'
import { useLoad } from '../hooks/useLoad'
import { formatDateTime, KIND_LABELS, SOURCE_LABELS, STATUS_LABELS } from '../utils/format'

// Messages for the `?strava=...` parameter added by the backend after the Strava consent page.
const STRAVA_RESULT_MESSAGES: Record<string, string> = {
  connected: 'Strava est connecté. Lance une première synchronisation.',
  denied: 'Connexion Strava annulée.',
  missing_scope:
    'Il faut laisser cochée l’autorisation « activités privées » sur Strava. Réessaie.',
  invalid_state: 'La connexion a expiré ou n’a pas été lancée depuis l’app. Réessaie.',
  error: 'Strava a refusé la connexion. Réessaie dans un instant.',
}

const REFRESH_WHILE_RUNNING_MS = 4000

export default function SourcesPage() {
  const [searchParams] = useSearchParams()
  const [actionMessage, setActionMessage] = useState<string | null>(
    STRAVA_RESULT_MESSAGES[searchParams.get('strava') ?? ''] ?? null,
  )
  const [importResult, setImportResult] = useState<ImportResult | null>(null)
  const [file, setFile] = useState<File | null>(null)

  // The three pieces of data are loaded together.
  const { data, error, reload } = useLoad(() =>
    Promise.all([fetchStravaStatus(), fetchGarminStatus(), fetchSyncLogs()]),
  )
  const [strava, garmin, logs] = data ?? [null, null, []]
  const message = actionMessage ?? (error ? errorText(error) : null)

  // While a sync is running, reload every few seconds to show its progress.
  const anyRunning = logs.some((log) => log.status === 'running')
  useEffect(() => {
    if (!anyRunning) return
    const timer = window.setInterval(reload, REFRESH_WHILE_RUNNING_MS)
    return () => window.clearInterval(timer)
  }, [anyRunning, reload])

  /** Run an action, show its message (or error), then reload the page data. */
  async function run(action: () => Promise<unknown>, success: string) {
    try {
      await action()
      setActionMessage(success)
    } catch (error) {
      setActionMessage(errorText(error))
    }
    reload()
  }

  async function onImport(event: FormEvent) {
    event.preventDefault() // stop the browser from reloading the page
    if (!file) return
    try {
      setImportResult(await importHealthFile(file))
      setActionMessage(null)
    } catch (error) {
      setActionMessage(errorText(error))
    }
    reload()
  }

  return (
    <>
      <h1>Sources de données</h1>
      {message && (
        <p className="notice" role="status">
          {message}
        </p>
      )}

      <Governance logs={logs} garmin={garmin} strava={strava} />

      <section className="card" aria-labelledby="garmin-title">
        <h2 id="garmin-title">Garmin Connect</h2>
        <p className="hint">Source principale : activités avec la fréquence cardiaque, sommeil.</p>
        {garmin === null ? (
          <p>Chargement…</p>
        ) : !garmin.configured ? (
          <p>
            Garmin n’est pas configuré (<code>GARMIN_EMAIL</code> et <code>GARMIN_PASSWORD</code>{' '}
            dans <code>.env</code>). Tu peux aussi importer un fichier ci-dessous.
          </p>
        ) : (
          <>
            <p>
              {garmin.activity_count} activités importées
              {garmin.activity_history_complete
                ? ', historique complet.'
                : ', historique en cours.'}
            </p>
            <p>
              {garmin.night_count} nuits et {garmin.day_count} jours importés
              {garmin.latest_day ? `, dernier jour : ${garmin.latest_day}.` : '.'}
            </p>
            <button
              type="button"
              onClick={() => void run(startGarminSync, 'Synchronisation Garmin lancée.')}
            >
              Synchroniser maintenant
            </button>
          </>
        )}
      </section>

      <section className="card" aria-labelledby="strava-title">
        <h2 id="strava-title">Strava</h2>
        <p className="hint">
          En complément : une activité déjà présente dans Garmin n’est comptée qu’une fois.
        </p>
        {strava === null ? (
          <p>Chargement…</p>
        ) : !strava.configured ? (
          <p>
            Strava n’est pas encore configuré : ajoute <code>STRAVA_CLIENT_ID</code> et{' '}
            <code>STRAVA_CLIENT_SECRET</code> dans <code>.env</code> (voir le guide
            docs/learning/01-strava-setup.md).
          </p>
        ) : !strava.connected ? (
          <a className="button" href={stravaConnectUrl}>
            Connecter Strava
          </a>
        ) : (
          <>
            <p>
              {strava.activity_count} activités importées
              {strava.history_complete ? ', historique complet.' : ', historique en cours.'}
            </p>
            <div className="actions">
              <button
                type="button"
                onClick={() => void run(startStravaSync, 'Synchronisation Strava lancée.')}
              >
                Synchroniser maintenant
              </button>
              <button
                type="button"
                className="secondary"
                onClick={() => void run(disconnectStrava, 'Strava est déconnecté.')}
              >
                Déconnecter
              </button>
            </div>
          </>
        )}
      </section>

      <section className="card" aria-labelledby="import-title">
        <h2 id="import-title">Importer un fichier</h2>
        <p className="hint">
          CSV au format du modèle (docs/templates) ou fichier <code>*_sleepData.json</code> de
          l’export Garmin.
        </p>
        <form onSubmit={(event) => void onImport(event)} className="actions">
          <input
            type="file"
            accept=".csv,.json"
            aria-label="Fichier à importer"
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
          <button type="submit" disabled={!file}>
            Importer
          </button>
        </form>
        {importResult && (
          <p role="status">
            {importResult.nights} nuits et {importResult.days} jours lus : {importResult.created}{' '}
            ajoutés, {importResult.updated} mis à jour.
            {importResult.warnings.length > 0 &&
              ` ${importResult.warnings.length} avertissement(s) : ${importResult.warnings
                .slice(0, 3)
                .join(' ; ')}`}
          </p>
        )}
      </section>

      <section className="card" aria-labelledby="logs-title">
        <h2 id="logs-title">Historique des synchronisations</h2>
        {logs.length === 0 ? (
          <p>Aucune synchronisation pour l’instant.</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Début</th>
                  <th>Source</th>
                  <th>Type</th>
                  <th>Statut</th>
                  <th>Ajoutés / mis à jour</th>
                </tr>
              </thead>
              <tbody>
                {logs.slice(0, 15).map((log) => (
                  <tr key={log.id} title={log.error ?? undefined}>
                    <td>{formatDateTime(log.started_at)}</td>
                    <td>{SOURCE_LABELS[log.source] ?? log.source}</td>
                    <td>{KIND_LABELS[log.kind] ?? log.kind}</td>
                    <td className={`log-status log-status--${log.status}`}>
                      {STATUS_LABELS[log.status] ?? log.status}
                    </td>
                    <td>
                      {log.items_created} / {log.items_updated}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  )
}

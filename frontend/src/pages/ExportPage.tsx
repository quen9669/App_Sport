// "Export" page (Réglages): choose what to export, download one ZIP with a CSV per
// category. The file itself comes from GET /api/export/csv (see api/export.ts).
import { useState } from 'react'

import { errorText } from '../api/http'
import { exportCsvUrl, fetchExportCategories, type ExportCategory } from '../api/export'
import { useLoad } from '../hooks/useLoad'

const GROUPS: { id: ExportCategory['group']; title: string }[] = [
  { id: 'training', title: 'Entraînement' },
  { id: 'health', title: 'Santé' },
  { id: 'other', title: 'Autre' },
]

// "Tout l'historique" = no start date; the others count back from today.
const PERIODS = [
  { label: 'Tout', days: null },
  { label: '12 mois', days: 365 },
  { label: '90 jours', days: 90 },
] as const

function daysAgoIso(days: number): string {
  const date = new Date()
  date.setDate(date.getDate() - days)
  return date.toLocaleDateString('sv-SE') // yyyy-mm-dd, in local time
}

export default function ExportPage() {
  const categories = useLoad(fetchExportCategories)
  // null = what the backend suggests (the `default` of each category) until FRANKS clicks.
  const [chosen, setChosen] = useState<Set<string> | null>(null)
  const [anonymise, setAnonymise] = useState(true)
  const [days, setDays] = useState<number | null>(null)

  const all = categories.data ?? []
  const selected = chosen ?? new Set(all.filter((c) => c.default).map((c) => c.key))

  const toggle = (key: string) => {
    const next = new Set(selected)
    if (!next.delete(key)) next.add(key)
    setChosen(next)
  }
  const keys = all.filter((c) => selected.has(c.key)).map((c) => c.key)

  return (
    <>
      <h1>Export</h1>
      <p className="subtitle">
        Un fichier ZIP avec un CSV par catégorie (séparateur « ; », ouvrable dans Excel)
      </p>
      {categories.error != null && (
        <p className="field-error" role="alert">
          {errorText(categories.error)}
        </p>
      )}
      {!categories.data && categories.error == null && <p className="hint">Chargement…</p>}
      {all.length > 0 && (
        <>
          <section className="card">
            <h2>Période</h2>
            <div className="segmented" role="group" aria-label="Période">
              {PERIODS.map((period) => (
                <button
                  key={period.label}
                  type="button"
                  className="secondary"
                  aria-pressed={days === period.days}
                  onClick={() => setDays(period.days)}
                >
                  {period.label}
                </button>
              ))}
            </div>
          </section>
          {GROUPS.map((group) => (
            <section className="card" key={group.id}>
              <h2>{group.title}</h2>
              {all
                .filter((c) => c.group === group.id)
                .map((category) => (
                  <label className="checkbox" key={category.key}>
                    <input
                      type="checkbox"
                      checked={selected.has(category.key)}
                      onChange={() => toggle(category.key)}
                    />{' '}
                    {category.label}
                  </label>
                ))}
            </section>
          ))}
          <section className="card">
            <h2>Confidentialité</h2>
            <label className="checkbox">
              <input
                type="checkbox"
                checked={anonymise}
                onChange={(e) => setAnonymise(e.target.checked)}
              />{' '}
              Anonymiser
            </label>
            <p className="hint">
              Retire les noms d’activités, notes, lieux, villes, coordonnées GPS, identifiants
              Strava/Garmin et la date de naissance (remplacée par l’âge). Les dates sont gardées.
            </p>
          </section>
          {keys.length > 0 ? (
            <a
              className="button"
              href={exportCsvUrl(keys, anonymise, days === null ? null : daysAgoIso(days))}
              download
            >
              Télécharger l’export ({keys.length} {keys.length > 1 ? 'fichiers' : 'fichier'})
            </a>
          ) : (
            <p className="hint">Coche au moins une catégorie.</p>
          )}
        </>
      )}
    </>
  )
}

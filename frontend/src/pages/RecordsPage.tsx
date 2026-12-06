// "Mes records": one card per sport with its best performances and when they were set.
// Everything is computed by the backend (app/services/records.py).
import { fetchRecordsOverview } from '../api/records'
import { AgeLegend, SportCard } from '../components/records/RecordsCards'
import { useLoad } from '../hooks/useLoad'

export default function RecordsPage() {
  const { data, error } = useLoad(fetchRecordsOverview)
  return (
    <>
      <h1>Mes records</h1>
      {error !== null && (
        <p className="field-error" role="alert">
          Impossible de charger tes records.
        </p>
      )}
      {!data && error === null && <p className="hint">Chargement…</p>}
      {data && (
        <>
          <AgeLegend />
          <div className="records-grid">
            {data.map((sport) => (
              <SportCard key={sport.sport} records={sport} />
            ))}
          </div>
        </>
      )}
    </>
  )
}

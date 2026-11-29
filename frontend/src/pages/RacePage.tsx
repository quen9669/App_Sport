// "Course" page: current running form (VDOT), predicted race times, training
// paces, and the race FRANKS is preparing with its pace plan and feasibility.
// Every number is computed by the backend (app/services/race/); this page only
// displays it and sends the target race or a run to leave out.
import { useState } from 'react'
import { errorText } from '../api/http'
import { deleteRaceTarget, fetchRace, type Race, saveRaceTarget, setRunExcluded } from '../api/race'
import { useLoad } from '../hooks/useLoad'
import { FormCard, PredictionsCard, ZonesCard } from '../components/race/RaceCards'
import { TargetCard } from '../components/race/TargetCard'
import { EffortsCard } from '../components/race/EffortsCard'

export default function RacePage() {
  const loaded = useLoad(fetchRace)
  const race = loaded.data
  const [actionError, setActionError] = useState<string | null>(null)
  const error =
    actionError ?? (loaded.error ? 'Impossible de charger le prédicteur de course.' : null)

  // Every change answers with the whole screen: no second request needed.
  async function change(action: () => Promise<Race>): Promise<boolean> {
    setActionError(null)
    try {
      loaded.replace(await action())
      return true
    } catch (err) {
      setActionError(errorText(err))
      return false
    }
  }

  return (
    <>
      <h1>Course</h1>
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
      {!race && !error && <p className="hint">Chargement…</p>}
      {race && (
        <>
          <FormCard form={race.form} />
          <TargetCard
            race={race}
            onSave={(target) => change(() => saveRaceTarget(target))}
            onDelete={() => change(() => deleteRaceTarget())}
          />
          {race.predictions.length > 0 && <PredictionsCard race={race} />}
          {race.zones.length > 0 && <ZonesCard race={race} />}
          <EffortsCard
            form={race.form}
            onExclude={(id, excluded) => change(() => setRunExcluded(id, excluded))}
          />
        </>
      )}
    </>
  )
}

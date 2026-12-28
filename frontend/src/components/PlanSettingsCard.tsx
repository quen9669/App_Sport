// Réglages › Profil: how many weeks "Recalculer mon plan" covers when the goal has no date.
// With a date, the coach plans every week up to it (at most 11 weeks).
import { useState } from 'react'

import { errorText } from '../api/http'
import { fetchPlanSettings, savePlanSettings } from '../api/profile'
import { useLoad } from '../hooks/useLoad'

function Form({ initial }: { initial: number }) {
  const [weeks, setWeeks] = useState(String(initial))
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function onSave() {
    setMessage('')
    setError('')
    try {
      await savePlanSettings({ plan_weeks: Number(weeks) })
      setMessage('Enregistré.')
    } catch (e) {
      setError(errorText(e))
    }
  }

  return (
    <section className="card" aria-labelledby="plan-settings-title">
      <h2 id="plan-settings-title">Plan</h2>
      <p className="hint">
        « Recalculer mon plan » refait les semaines jusqu’à la date de ton objectif. Sans date, il
        en refait ce nombre.
      </p>
      <form
        className="form form--inline"
        onSubmit={(event) => {
          event.preventDefault()
          void onSave()
        }}
      >
        <label>
          Semaines sans date d’objectif
          <input
            type="number"
            min={1}
            max={10}
            value={weeks}
            onChange={(e) => setWeeks(e.target.value)}
          />
        </label>
        <button type="submit" className="secondary">
          Enregistrer
        </button>
      </form>
      {message && <p role="status">{message}</p>}
      {error && <p role="alert">{error}</p>}
    </section>
  )
}

export default function PlanSettingsCard() {
  const { data } = useLoad(fetchPlanSettings)
  if (!data) return null
  // `key`: remount if a fresher answer replaces the kept one (see PlanGoalCard).
  return <Form key={data.plan_weeks} initial={data.plan_weeks} />
}

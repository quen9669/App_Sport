// "Mon objectif" + "Recalculer mon plan" (Mon plan page).
// FRANKS writes where he wants to be and when; the button hands the training coach a
// question and opens the coach page. The coach reads the goal, what was really done and the
// recovery by itself (its tools), then proposes the weeks to redo: nothing changes until
// FRANKS accepts each week.
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { fetchMainGoal, saveMainGoal } from '../api/profile'
import { errorText } from '../api/http'
import { useLoad } from '../hooks/useLoad'
import { setPendingQuestion } from '../utils/strengthGoals'

export const RECALCULATE_QUESTION =
  'Recalcule mon plan. Je ne le suis pas toujours : pars de ce que j’ai réellement fait ' +
  '(activités, charge, récupération, séances cochées) et de mon objectif, puis révise mon ' +
  'programme actuel : propose-moi les semaines jusqu’à mon objectif.'

function Form({ initial }: { initial: { text: string; date: string } }) {
  const navigate = useNavigate()
  const [text, setText] = useState(initial.text)
  const [date, setDate] = useState(initial.date)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  const save = () => saveMainGoal({ main_goal: text.trim() || null, main_goal_date: date || null })

  async function onSave() {
    setError('')
    try {
      await save()
      setSaved(true)
    } catch (e) {
      setError(errorText(e))
    }
  }

  async function onRecalculate() {
    setError('')
    try {
      await save() // the coach reads the goal from the database
      setPendingQuestion(RECALCULATE_QUESTION)
      navigate('/coach')
    } catch (e) {
      setError(errorText(e))
    }
  }

  return (
    <section className="card" aria-labelledby="goal-title">
      <h2 id="goal-title">Mon objectif</h2>
      <p className="hint">
        Écris où tu veux en être et quand. Le coach s’en sert pour refaire ton plan à partir de ce
        que tu fais vraiment.
      </p>
      <form
        className="form"
        onSubmit={(event) => {
          event.preventDefault()
          void onSave()
        }}
      >
        <label>
          Objectif
          <input
            value={text}
            maxLength={300}
            placeholder="Meilleure forme possible pour le ski hors-piste"
            onChange={(e) => {
              setText(e.target.value)
              setSaved(false)
            }}
          />
        </label>
        <label>
          Date
          <input
            type="date"
            value={date}
            onChange={(e) => {
              setDate(e.target.value)
              setSaved(false)
            }}
          />
        </label>
        <div className="form__actions">
          <button type="submit" className="secondary">
            Enregistrer
          </button>
          <button type="button" onClick={() => void onRecalculate()}>
            Recalculer mon plan
          </button>
        </div>
        {saved && <p role="status">Objectif enregistré.</p>}
        {error && <p role="alert">{error}</p>}
      </form>
    </section>
  )
}

export default function PlanGoalCard() {
  const { data } = useLoad(fetchMainGoal)
  // Wait for the goal so the fields start with the saved values.
  if (!data) return null
  // `key`: the form starts from the saved goal, and `useLoad` may first hand over an older kept
  // answer. Remounting when the fresh answer differs stops a stale (empty) form from being saved
  // over the real goal, e.g. by "Recalculer mon plan".
  return (
    <Form
      key={`${data.main_goal}|${data.main_goal_date}`}
      initial={{ text: data.main_goal ?? '', date: data.main_goal_date ?? '' }}
    />
  )
}

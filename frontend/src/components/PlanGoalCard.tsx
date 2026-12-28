// "Mes objectifs" + "Recalculer mon plan" (Mon plan page).
// FRANKS writes where he wants to be and when (one or several goals, each main or secondary);
// the button hands the training coach a question and opens the coach page. The coach reads the
// goals, what was really done and the recovery by itself (its tools), then proposes the weeks
// to redo: nothing changes until FRANKS accepts them.
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { errorText } from '../api/http'
import { fetchPlanGoals, MAX_PLAN_GOALS, type PlanGoal, savePlanGoals } from '../api/profile'
import { useLoad } from '../hooks/useLoad'
import { setPendingQuestion } from '../utils/strengthGoals'

export const RECALCULATE_QUESTION =
  'Recalcule mon plan. Je ne le suis pas toujours : pars de ce que j’ai réellement fait ' +
  '(activités, charge, récupération, séances cochées) et de mes objectifs, puis révise mon ' +
  'programme actuel : propose-moi les semaines jusqu’à mon objectif.'

const EMPTY: PlanGoal = { text: '', goal_date: null, priority: 'main' }

function Form({ initial }: { initial: PlanGoal[] }) {
  const navigate = useNavigate()
  const [goals, setGoals] = useState<PlanGoal[]>(initial.length > 0 ? initial : [{ ...EMPTY }])
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)

  const change = (index: number, patch: Partial<PlanGoal>) => {
    setGoals((current) => current.map((goal, i) => (i === index ? { ...goal, ...patch } : goal)))
    setSaved(false)
  }
  // Rows left empty are not goals: they are dropped when saving.
  const save = () => savePlanGoals(goals.filter((goal) => goal.text.trim() !== ''))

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
      await save() // the coach reads the goals from the database
      setPendingQuestion(RECALCULATE_QUESTION)
      navigate('/coach')
    } catch (e) {
      setError(errorText(e))
    }
  }

  return (
    <section className="card" aria-labelledby="goal-title">
      <h2 id="goal-title">Mes objectifs</h2>
      <p className="hint">
        Écris où tu veux en être et quand. Le coach les sert tous : l’objectif principal guide la
        charge, un secondaire garde sa place. Sans date, il refait le nombre de semaines réglé dans
        Profil.
      </p>
      <form
        className="form"
        onSubmit={(event) => {
          event.preventDefault()
          void onSave()
        }}
      >
        {goals.map((goal, i) => (
          <fieldset key={i} className="goal-row">
            <legend>Objectif {i + 1}</legend>
            <label>
              Objectif
              <input
                value={goal.text}
                maxLength={300}
                placeholder="Meilleure forme possible pour le ski hors-piste"
                onChange={(e) => change(i, { text: e.target.value })}
              />
            </label>
            <label>
              Date (facultative)
              <input
                type="date"
                value={goal.goal_date ?? ''}
                onChange={(e) => change(i, { goal_date: e.target.value || null })}
              />
            </label>
            <label>
              Priorité
              <select
                value={goal.priority}
                onChange={(e) => change(i, { priority: e.target.value as PlanGoal['priority'] })}
              >
                <option value="main">Principal</option>
                <option value="secondary">Secondaire</option>
              </select>
            </label>
            {goals.length > 1 && (
              <button
                type="button"
                className="secondary"
                onClick={() => {
                  setGoals((current) => current.filter((_, j) => j !== i))
                  setSaved(false)
                }}
              >
                Retirer l’objectif {i + 1}
              </button>
            )}
          </fieldset>
        ))}
        {goals.length < MAX_PLAN_GOALS && (
          <button
            type="button"
            className="secondary"
            onClick={() => setGoals((current) => [...current, { ...EMPTY, priority: 'secondary' }])}
          >
            Ajouter un objectif
          </button>
        )}
        <div className="form__actions">
          <button type="submit" className="secondary">
            Enregistrer
          </button>
          <button type="button" onClick={() => void onRecalculate()}>
            Recalculer mon plan
          </button>
        </div>
        {saved && <p role="status">Objectifs enregistrés.</p>}
        {error && <p role="alert">{error}</p>}
      </form>
    </section>
  )
}

export default function PlanGoalCard() {
  const { data } = useLoad(fetchPlanGoals)
  // Wait for the goals so the fields start with the saved values.
  if (!data) return null
  // `key`: remount when a fresher answer replaces the kept one, so a stale (empty) form can
  // never be saved over the real goals (e.g. by "Recalculer mon plan").
  return <Form key={JSON.stringify(data.goals)} initial={data.goals} />
}

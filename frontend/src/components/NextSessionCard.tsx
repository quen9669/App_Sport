// "Prochaines séances": pick a goal (or write one) and the training coach
// proposes the next gym session from the history and loads. The answer is
// shown on the coach page, where the conversation can go on.
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { goalQuestion, setPendingQuestion, STRENGTH_GOALS } from '../utils/strengthGoals'

export default function NextSessionCard() {
  const navigate = useNavigate()
  const [custom, setCustom] = useState('')

  function ask(wish: string) {
    setPendingQuestion(goalQuestion(wish))
    navigate('/coach')
  }

  return (
    <section className="card" aria-labelledby="next-title">
      <h2 id="next-title">Prochaines séances</h2>
      <p className="hint">Choisis un objectif : le coach propose ta prochaine séance.</p>
      <div className="segmented exercise-picker__groups">
        {STRENGTH_GOALS.map((goal) => (
          <button
            key={goal.label}
            type="button"
            className="secondary"
            onClick={() => ask(goal.wish)}
          >
            {goal.label}
          </button>
        ))}
      </div>
      <form
        className="form form--inline"
        onSubmit={(event) => {
          event.preventDefault()
          if (custom.trim()) ask(custom.trim())
        }}
      >
        <label>
          Autre objectif
          <input value={custom} maxLength={200} onChange={(e) => setCustom(e.target.value)} />
        </label>
        <button type="submit" disabled={!custom.trim()}>
          Demander au coach
        </button>
      </form>
    </section>
  )
}

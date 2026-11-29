// "Ce que le coach retient": the durable facts the coach gets with every
// question. The coach can only propose one; FRANKS accepts, corrects or
// removes it, and can add his own.
import { useState } from 'react'

import {
  addMemory,
  type CoachMemory,
  type CoachName,
  deleteMemory,
  fetchMemories,
  updateMemory,
} from '../api/client'
import { useLoad } from '../hooks/useLoad'

interface Props {
  coach: CoachName
  refreshKey: number // changes after each answer: the coach may have proposed something
}

export default function CoachMemories({ coach, refreshKey }: Props) {
  const [draft, setDraft] = useState('')
  const [actionError, setActionError] = useState<string | null>(null)
  const {
    data,
    error: loadError,
    replace,
  } = useLoad(() => fetchMemories(coach), [coach, refreshKey])
  const memories = data ?? []
  const error = actionError ?? (loadError ? 'Impossible de charger la mémoire du coach.' : null)

  async function act(action: () => Promise<unknown>) {
    setActionError(null)
    try {
      await action()
      replace(await fetchMemories(coach))
    } catch {
      setActionError('La modification n’a pas pu être enregistrée.')
    }
  }

  const proposed = memories.filter((m) => m.status === 'proposed')
  const accepted = memories.filter((m) => m.status === 'accepted')

  return (
    <section className="card" aria-labelledby="memory-title">
      <h2 id="memory-title">Ce que le coach retient</h2>
      <p className="hint">
        Ces informations sont données au coach à chaque question. Il peut en proposer, c’est toi qui
        valides.
      </p>
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
      {proposed.length > 0 && (
        <>
          <h3>Propositions du coach</h3>
          <ul className="goal-list">
            {proposed.map((memory) => (
              <li key={memory.id}>
                <span>{memory.text}</span>
                <span className="actions">
                  <button
                    type="button"
                    className="button"
                    onClick={() => act(() => updateMemory(memory.id, { accepted: true }))}
                  >
                    Accepter
                  </button>
                  <button
                    type="button"
                    className="secondary"
                    onClick={() => act(() => deleteMemory(memory.id))}
                  >
                    Refuser
                  </button>
                </span>
              </li>
            ))}
          </ul>
        </>
      )}
      {accepted.length === 0 ? (
        <p className="hint">Rien pour l’instant.</p>
      ) : (
        <ul className="goal-list">
          {accepted.map((memory) => (
            <li key={memory.id}>
              <span>{memory.text}</span>
              <button
                type="button"
                className="secondary"
                aria-label={`Oublier « ${memory.text} »`}
                onClick={() => act(() => deleteMemory(memory.id))}
              >
                Oublier
              </button>
            </li>
          ))}
        </ul>
      )}
      <form
        className="form form--inline"
        aria-label="Ajouter un souvenir"
        onSubmit={(event) => {
          event.preventDefault()
          const text = draft.trim()
          if (!text) return
          void act(() => addMemory(coach, text)).then(() => setDraft(''))
        }}
      >
        <label>
          À retenir
          <input
            value={draft}
            maxLength={300}
            placeholder="ex. Pas de course le lundi"
            onChange={(event) => setDraft(event.target.value)}
          />
        </label>
        <button type="submit" className="button">
          Ajouter
        </button>
      </form>
    </section>
  )
}

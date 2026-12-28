// A week of sessions proposed by the coach. In the chat it has "Accepter",
// "Modifier" and "Refuser"; on the Accueil page (accepted plan) it is read-only.
// Built from React elements only: the texts come from the model.
import type { ReactNode } from 'react'

import type { CoachPlan } from '../api/coach'
import { KINDS } from '../utils/planKinds'
import { formatShortDate } from '../utils/format'
import { diffWeek, type SessionChange } from '../utils/planDiff'
import { type PaceTargets, workoutLines } from '../utils/workout'

const STATUS_TEXT: Record<CoachPlan['status'], string> = {
  proposed: 'Proposé',
  accepted: 'Accepté : il est dans Mon plan',
  rejected: 'Refusé',
  replaced: 'Remplacé par un plan plus récent',
}

/** "lun. 19 oct." from a plain ISO date (no timezone shift). */
function dayLabel(isoDate: string): string {
  const [year, month, day] = isoDate.split('-').map(Number) as [number, number, number]
  const weekday = new Date(Date.UTC(year, month - 1, day)).toLocaleDateString('fr-FR', {
    timeZone: 'UTC',
    weekday: 'short',
  })
  return `${weekday} ${formatShortDate(isoDate)}`
}

interface Props {
  plan: CoachPlan
  /** Chat only: accept or reject the plan. */
  onDecide?: (accepted: boolean) => void
  /** Chat only: start a message asking the coach to change the plan. */
  onModify?: () => void
  disabled?: boolean
  /** Pace range of each zone, to show the paces of the runs' steps. */
  paceTargets?: PaceTargets
  /** Mon plan page: buttons under a session (send a run to Garmin...). */
  sessionActions?: (index: number) => ReactNode
  /** Chat only: the sessions already accepted for this week, to show what the proposal changes. */
  compareWith?: CoachPlan['sessions']
}

const CHANGE_TEXT: Record<SessionChange, string | null> = {
  new: 'Nouveau',
  changed: 'Modifié',
  same: null,
}

export default function PlanCard({
  plan,
  onDecide,
  onModify,
  disabled,
  paceTargets = {},
  sessionActions,
  compareWith,
}: Props) {
  const title = `Plan de la semaine du ${formatShortDate(plan.week_start)}`
  const diff = compareWith && compareWith.length > 0 ? diffWeek(plan.sessions, compareWith) : null
  return (
    <article className="plan-card" aria-label={title}>
      <h3>{title}</h3>
      <p>{plan.summary}</p>
      <ol className="plan-sessions">
        {plan.sessions.map((session, i) => {
          const kind = KINDS[session.kind]
          const change = diff ? CHANGE_TEXT[diff.changes[i] ?? 'same'] : null
          return (
            <li key={i} className={`plan-session plan-session--${session.kind}`}>
              <span className="plan-day">{dayLabel(session.day)}</span>
              <span>
                <span aria-hidden="true">{kind.emoji} </span>
                <strong>{session.title}</strong>
                {change && <span className="plan-change"> {change}</span>}
                <span className="visually-hidden"> ({kind.label})</span>
                {session.duration_min > 0 && ` · ${session.duration_min} min`}
                {session.intensity && ` · ${session.intensity}`}
                {session.details && <span className="plan-details">{session.details}</span>}
                {session.workout && (
                  <ol className="workout-steps" aria-label={`Étapes : ${session.title}`}>
                    {workoutLines(session.workout, paceTargets).map((line, j) => (
                      <li key={j}>{line}</li>
                    ))}
                  </ol>
                )}
                <span className="hint plan-why">{session.why}</span>
                {sessionActions?.(i)}
              </span>
            </li>
          )
        })}
      </ol>
      {diff && diff.removed.length > 0 && (
        <p className="hint plan-removed">
          Retiré de ton plan actuel :{' '}
          {diff.removed.map((s) => `${dayLabel(s.day)} ${s.title}`).join(' · ')}
        </p>
      )}
      {plan.status === 'proposed' && onDecide ? (
        <div className="plan-actions">
          <button type="button" onClick={() => onDecide(true)} disabled={disabled}>
            Accepter
          </button>
          <button type="button" className="secondary" onClick={onModify} disabled={disabled}>
            Modifier
          </button>
          <button
            type="button"
            className="secondary"
            onClick={() => onDecide(false)}
            disabled={disabled}
          >
            Refuser
          </button>
        </div>
      ) : (
        onDecide && <p className="hint">{STATUS_TEXT[plan.status]}</p>
      )}
    </article>
  )
}

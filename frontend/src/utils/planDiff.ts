// Compares a week proposed by the coach with the week FRANKS has already accepted, so the card
// can say what is new, what changed and what disappears. A session is matched by day and kind
// (a run on Wednesday replaces the run of Wednesday); same title and duration = unchanged.
import type { PlanSession } from '../api/coach'

export type SessionChange = 'new' | 'changed' | 'same'

export interface WeekDiff {
  /** One entry per proposed session, in the same order. */
  changes: SessionChange[]
  /** Accepted sessions that the proposal no longer contains. */
  removed: PlanSession[]
}

export function diffWeek(proposed: PlanSession[], accepted: PlanSession[]): WeekDiff {
  const used = new Set<number>() // accepted sessions already matched
  const changes = proposed.map((session): SessionChange => {
    const match = accepted.findIndex(
      (old, i) => !used.has(i) && old.day === session.day && old.kind === session.kind,
    )
    if (match === -1) return 'new'
    used.add(match)
    const old = accepted[match]!
    return old.title === session.title && old.duration_min === session.duration_min
      ? 'same'
      : 'changed'
  })
  return { changes, removed: accepted.filter((_, i) => !used.has(i)) }
}

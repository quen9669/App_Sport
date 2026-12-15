// "Ma semaine": today's session from the accepted weekly plan, as one line
// that opens "Mon plan". Without a plan, a link to ask the coach for one.
import { Link } from 'react-router-dom'

import { fetchCurrentPlans } from '../api/coach'
import { useLoad } from '../hooks/useLoad'
import { todayIso } from '../utils/format'
import { KINDS } from '../utils/planKinds'

const DAY_MS = 86_400_000
const NEXT_DAYS = 6
const weekday = new Intl.DateTimeFormat('fr-FR', { timeZone: 'UTC', weekday: 'short' })

export default function TodayPlan({ today = todayIso() }: { today?: string }) {
  // Not essential: if the call fails, `plans` stays empty and the line stays hidden.
  const { data: plans } = useLoad(fetchCurrentPlans)

  if (!plans) return null
  const plan = plans.this_week
  if (!plan) {
    return (
      <Link to="/coach" className="card card-link card-hero">
        <span className="hint">Aujourd’hui dans ton plan</span>
        <span>Pas de plan accepté : demande-le au coach</span>
      </Link>
    )
  }
  const all = [...plan.sessions, ...(plans.next_week?.sessions ?? [])]
  const sessions = all.filter((session) => session.day === today)
  // The next days as "mar. 🏃": the quick forecast under today's session.
  const next = Array.from({ length: NEXT_DAYS }, (_, i) => {
    const day = new Date(new Date(`${today}T00:00:00Z`).getTime() + (i + 1) * DAY_MS)
    const iso = day.toISOString().slice(0, 10)
    const emojis = all.filter((s) => s.day === iso).map((s) => KINDS[s.kind].emoji)
    return emojis.length ? `${weekday.format(day)} ${emojis.join('')}` : null
  }).filter(Boolean)
  const text =
    sessions.length === 0
      ? 'Rien de prévu'
      : sessions
          .map((s) =>
            [
              `${KINDS[s.kind].emoji} ${s.title}${s.garmin ? ' ⌚' : ''}`,
              s.duration_min > 0 ? `${s.duration_min} min` : '',
              s.intensity,
            ]
              .filter(Boolean)
              .join(' · '),
          )
          .join(' + ')
  return (
    <Link to="/plan" className="card card-link card-hero">
      <span className="hint">Aujourd’hui dans ton plan</span>
      <strong>{text}</strong>
      {sessions.flatMap((s) => s.exercises ?? []).length > 0 && (
        <span className="hero-sub">
          {sessions
            .flatMap((s) => s.exercises ?? [])
            .map((e) => e.name)
            .join(' · ')}
        </span>
      )}
      {next.length > 0 && <span className="hero-sub">{next.join('  ·  ')}</span>}
    </Link>
  )
}

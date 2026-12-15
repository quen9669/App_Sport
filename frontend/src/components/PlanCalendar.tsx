// Month calendar of the accepted plans (the ski programme and the coach's weeks): one
// emoji per session, a tap opens the day with everything FRANKS can do with it.
// The .ics link downloads every session for the phone or Google calendar.
import { useState } from 'react'

import { fetchPlansRange } from '../api/coach'
import { useLoad } from '../hooks/useLoad'
import { todayIso } from '../utils/format'
import { KINDS } from '../utils/planKinds'
import SessionDetail from './SessionDetail'

const DAY_MS = 86_400_000
const WEEKDAYS = ['lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.', 'dim.']

/** "2026-12-16" -> Date at UTC midnight; days are only added, so no timezone shift. */
const parse = (day: string) => new Date(`${day}T00:00:00Z`)
const iso = (date: Date) => date.toISOString().slice(0, 10)
/** Monday on or before the date (getUTCDay: 0 = Sunday). */
const mondayOf = (date: Date) => new Date(date.getTime() - ((date.getUTCDay() + 6) % 7) * DAY_MS)
const monthFormat = new Intl.DateTimeFormat('fr-FR', {
  timeZone: 'UTC',
  month: 'long',
  year: 'numeric',
})
const dayFormat = new Intl.DateTimeFormat('fr-FR', {
  timeZone: 'UTC',
  weekday: 'long',
  day: 'numeric',
  month: 'long',
})

export default function PlanCalendar({ today = todayIso() }: { today?: string }) {
  const [first, setFirst] = useState(() => parse(`${today.slice(0, 7)}-01`))
  const [selected, setSelected] = useState(today)
  const lastOfMonth = new Date(Date.UTC(first.getUTCFullYear(), first.getUTCMonth() + 1, 0))
  const gridStart = mondayOf(first)
  const gridEnd = new Date(mondayOf(lastOfMonth).getTime() + 6 * DAY_MS)
  const { data, reload } = useLoad(
    () => fetchPlansRange(iso(gridStart), iso(gridEnd)),
    [iso(gridStart), iso(gridEnd)],
  )

  // Sessions by day, remembering the plan and the index the backend needs.
  const byDay = new Map<
    string,
    { plan: NonNullable<typeof data>['plans'][number]; index: number }[]
  >()
  for (const plan of data?.plans ?? []) {
    plan.sessions.forEach((session, index) => {
      byDay.set(session.day, [...(byDay.get(session.day) ?? []), { plan, index }])
    })
  }
  const cells: string[] = []
  for (let t = gridStart.getTime(); t <= gridEnd.getTime(); t += DAY_MS)
    cells.push(iso(new Date(t)))
  const shift = (months: number) =>
    setFirst(new Date(Date.UTC(first.getUTCFullYear(), first.getUTCMonth() + months, 1)))

  return (
    <section className="card" aria-labelledby="calendar-title">
      <h2 id="calendar-title">Calendrier</h2>
      <div className="calendar-head">
        <button
          type="button"
          className="secondary"
          aria-label="Mois précédent"
          onClick={() => shift(-1)}
        >
          ‹
        </button>
        <strong>{monthFormat.format(first)}</strong>
        <button
          type="button"
          className="secondary"
          aria-label="Mois suivant"
          onClick={() => shift(1)}
        >
          ›
        </button>
        <a className="calendar-export" href="/api/coach/plans/calendar.ics" download>
          Exporter .ics
        </a>
      </div>
      <div className="plan-calendar">
        {WEEKDAYS.map((name) => (
          <span key={name} className="hint">
            {name}
          </span>
        ))}
        {cells.map((day) => {
          const sessions = byDay.get(day) ?? []
          const inMonth = day.slice(0, 7) === iso(first).slice(0, 7)
          const titles = sessions.map(({ plan, index }) => plan.sessions[index]?.title).join(', ')
          return (
            <button
              key={day}
              type="button"
              className={`calendar-day${day === selected ? ' selected' : ''}${day === today ? ' today' : ''}${inMonth ? '' : ' outside'}`}
              aria-pressed={day === selected}
              aria-label={`${dayFormat.format(parse(day))}${titles ? ` : ${titles}` : ''}`}
              onClick={() => setSelected(day)}
            >
              <span>{Number(day.slice(8))}</span>
              <span aria-hidden="true">
                {sessions.map(({ plan, index }) => {
                  const session = plan.sessions[index]
                  return session?.done ? '✅' : session && KINDS[session.kind].emoji
                })}
              </span>
            </button>
          )
        })}
      </div>
      <h3 className="calendar-selected">{dayFormat.format(parse(selected))}</h3>
      {(byDay.get(selected) ?? []).length === 0 ? (
        <p className="hint">Rien de prévu ce jour-là.</p>
      ) : (
        (byDay.get(selected) ?? []).map(({ plan, index }) => (
          <SessionDetail
            key={`${plan.id}-${index}`}
            plan={plan}
            index={index}
            paceTargets={data?.pace_targets ?? {}}
            onChange={reload}
          />
        ))
      )}
    </section>
  )
}

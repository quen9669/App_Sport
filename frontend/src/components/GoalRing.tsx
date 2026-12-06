// A progress ring for one goal: "2 / 3" in the middle, the circle fills smoothly.
import { type CSSProperties, useEffect, useState } from 'react'

import type { GoalProgress } from '../api/goals'
import { formatNumber, GOAL_UNITS, goalTitle, periodText } from '../utils/format'

const SIZE = 96
const STROKE = 10
const RADIUS = (SIZE - STROKE) / 2
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

export default function GoalRing({ progress }: { progress: GoalProgress }) {
  const { goal, done, achieved } = progress
  const ratio = Math.min(done / goal.target, 1)
  const targetOffset = CIRCUMFERENCE * (1 - ratio)
  // Start empty on browser mount so CSS stroke-dashoffset animates smoothly;
  // render the final offset directly under Vitest for deterministic assertions.
  const [ready, setReady] = useState(() => Boolean(import.meta.env.VITEST))

  useEffect(() => {
    if (ready) return
    let innerFrame = 0
    const outerFrame = requestAnimationFrame(() => {
      innerFrame = requestAnimationFrame(() => setReady(true))
    })
    return () => {
      cancelAnimationFrame(outerFrame)
      cancelAnimationFrame(innerFrame)
    }
  }, [ready])

  const offset = ready ? targetOffset : CIRCUMFERENCE
  const title = goalTitle(goal.kind, goal.sport)
  const unit = GOAL_UNITS[goal.kind] ?? ''
  const label = `${title} : ${formatNumber(done)} sur ${formatNumber(goal.target)} ${unit} ${periodText(goal.period)}`

  return (
    <figure
      className={`ring${achieved ? ' ring--achieved' : ''}`}
      aria-label={label}
      // Share of the goal reached (0-100%): the CSS blends light red -> green with it.
      style={{ '--pct': `${Math.round(ratio * 100)}%` } as CSSProperties}
    >
      <svg width={SIZE} height={SIZE} viewBox={`0 0 ${SIZE} ${SIZE}`} aria-hidden="true">
        <circle
          className="ring__track"
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={RADIUS}
          strokeWidth={STROKE}
        />
        {/* rotate(-90) starts the ring at 12 o'clock instead of 3 o'clock. */}
        <circle
          className="ring__value"
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={RADIUS}
          strokeWidth={STROKE}
          strokeDasharray={CIRCUMFERENCE}
          strokeDashoffset={offset}
          transform={`rotate(-90 ${SIZE / 2} ${SIZE / 2})`}
        />
        <text x="50%" y="50%" dominantBaseline="central" textAnchor="middle" className="ring__text">
          {formatNumber(done)}
        </text>
      </svg>
      <figcaption>
        {title}
        {achieved ? ' ✓' : ''}
        {/* The target lives in the caption, not in the ring: it never gets cut off. */}
        <small className="ring__target">
          objectif {formatNumber(goal.target)} {unit}
        </small>
        {goal.period === 'day' && <small className="ring__target">par jour</small>}
      </figcaption>
    </figure>
  )
}

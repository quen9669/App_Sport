// One bar per ISO week (current week last) or per day, used for the training
// load, the Garmin intensity minutes, steps and floors. Loaded on demand
// (React.lazy in HealthPage). The target of a goal, if any, is a dashed line.
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { CHART_ANIMATED, CHART_ANIMATION_MS, CHART_TOOLTIP_STYLE } from '../utils/chart'
import { formatShortDate } from '../utils/format'

export interface WeekValue {
  date: string // ISO date: the week's Monday, or the day
  value: number
}

interface Props {
  weeks: WeekValue[]
  name: string // shown in the tooltip, e.g. "Charge"
  unit?: string // added after the value in the tooltip, e.g. "min"
  target: number | null
}

export default function WeeklyBarChart({ weeks, name, unit, target }: Props) {
  const rows = weeks.map((week) => ({ label: formatShortDate(week.date), value: week.value }))
  const suffix = unit ? ` ${unit}` : ''
  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: -16 }}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="label" stroke="var(--text-muted)" fontSize={12} />
          {/* Without this domain, a target above every bar would be cut off. */}
          <YAxis
            stroke="var(--text-muted)"
            fontSize={12}
            domain={[0, (max: number) => Math.max(max, target ?? 0)]}
          />
          <Tooltip
            formatter={(value) => [`${String(value)}${suffix}`, name]}
            contentStyle={CHART_TOOLTIP_STYLE}
            cursor={{ fill: 'var(--border)', opacity: 0.35 }}
          />
          <Bar
            dataKey="value"
            name={name}
            fill="var(--series-1)"
            radius={[6, 6, 0, 0]}
            isAnimationActive={CHART_ANIMATED}
            animationDuration={CHART_ANIMATION_MS}
          >
            {/* With a goal: green when reached, a very light red when not (same colours as
                the rings of "Ma semaine"; the goal is only a guide, so no alarm red). */}
            {target !== null &&
              rows.map((row) => (
                <Cell
                  key={row.label}
                  fill={row.value >= target ? 'var(--goal-met)' : 'var(--goal-miss)'}
                />
              ))}
          </Bar>
          {target !== null && (
            <ReferenceLine
              y={target}
              stroke="var(--accent)"
              strokeDasharray="6 4"
              strokeWidth={2}
              ifOverflow="extendDomain"
              label={{
                value: `Objectif ${target}${suffix}`,
                position: 'insideTopRight',
                fill: 'var(--text)',
                fontSize: 12,
              }}
            />
          )}
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

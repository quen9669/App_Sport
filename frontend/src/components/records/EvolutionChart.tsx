// How one record evolved: every outing is a dot, the line is the record as it stood
// that day (it only goes up for a record, down for a time), and the three best
// outings carry a gold, silver or bronze medal with their value. Loaded on demand
// (React.lazy in RecordsSportPage), like the other charts.
import {
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { RecordMetric } from '../../api/records'
import { CHART_ANIMATED, CHART_ANIMATION_MS, CHART_TOOLTIP_STYLE } from '../../utils/chart'
import { formatShortDate } from '../../utils/format'
import { type ChartRow, formatRecordValue, MEDAL_NAMES } from '../../utils/records'

interface DotProps {
  cx?: number
  cy?: number
  payload?: ChartRow
  color: string
  write: (value: number) => string
}

/** One dot per outing; a medal (with its value) for the podium. */
function OutingDot({ cx, cy, payload, color, write }: DotProps) {
  if (cx === undefined || cy === undefined || !payload) return <g />
  if (payload.rank === null) {
    return <circle cx={cx} cy={cy} r={3.5} fill="var(--surface)" stroke={color} strokeWidth={2} />
  }
  const medal = `var(--medal-${{ 1: 'gold', 2: 'silver', 3: 'bronze' }[payload.rank]})`
  return (
    <g>
      <circle cx={cx} cy={cy} r={8} fill={medal} stroke="var(--surface)" strokeWidth={2} />
      <text x={cx} y={cy + 3.5} textAnchor="middle" fontSize={10} fontWeight={700} fill="#fff">
        {payload.rank}
      </text>
      <text
        x={cx}
        y={cy - 13}
        textAnchor="middle"
        fontSize={11}
        fontWeight={700}
        fill="var(--text)"
      >
        {write(payload.value)}
      </text>
    </g>
  )
}

export default function EvolutionChart({
  metric,
  rows,
  color,
}: {
  metric: RecordMetric
  rows: ChartRow[]
  color: string
}) {
  const write = (value: number) => formatRecordValue(metric.kind, value)

  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={280}>
        <ComposedChart data={rows} margin={{ top: 26, right: 16, bottom: 0, left: 0 }}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
          <XAxis
            dataKey="t"
            type="number"
            scale="time"
            domain={['dataMin', 'dataMax']}
            stroke="var(--text-muted)"
            fontSize={12}
            tickFormatter={(t: number) => formatShortDate(new Date(t).toISOString().slice(0, 10))}
            padding={{ left: 16, right: 16 }}
          />
          {/* A shorter time is better: the axis is flipped so that "up" always means progress. */}
          <YAxis
            stroke="var(--text-muted)"
            fontSize={12}
            width={64}
            reversed={!metric.higher_is_better}
            domain={['auto', 'auto']}
            tickFormatter={(v: number) => write(v)}
          />
          <Tooltip
            contentStyle={CHART_TOOLTIP_STYLE}
            labelFormatter={(t) => formatShortDate(new Date(Number(t)).toISOString().slice(0, 10))}
            formatter={(value, name, item) => {
              const rank = (item.payload as ChartRow).rank
              const medal = rank ? ` · médaille ${MEDAL_NAMES[rank]}` : ''
              return [`${write(Number(value))}${medal}`, String(name)]
            }}
          />
          <Line
            dataKey="record"
            name="Record du moment"
            type="stepAfter"
            stroke={color}
            strokeWidth={2.5}
            strokeOpacity={0.45}
            dot={false}
            activeDot={false}
            isAnimationActive={CHART_ANIMATED}
            animationDuration={CHART_ANIMATION_MS}
          />
          <Line
            dataKey="value"
            name={metric.label}
            stroke="none"
            dot={<OutingDot color={color} write={write} />}
            activeDot={{ r: 6, fill: color }}
            isAnimationActive={false}
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}

// Best power over each duration (1 s to 60 min), all-time. Click a point to open
// the evolution of that duration below. Loaded on demand (React.lazy).
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceDot,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { RecordMetric } from '../../api/records'
import { CHART_ANIMATED, CHART_ANIMATION_MS, CHART_TOOLTIP_STYLE } from '../../utils/chart'
import { formatRecordDate } from '../../utils/records'

export default function PowerCurveChart({
  metrics,
  selected,
  onSelect,
  color,
}: {
  metrics: RecordMetric[]
  selected: string
  onSelect: (key: string) => void
  color: string
}) {
  const rows = metrics
    .filter((metric) => metric.best)
    .map((metric) => ({
      key: metric.key,
      label: metric.label,
      watts: Math.round(metric.best!.value),
      day: metric.best!.day,
    }))
  const current = rows.find((row) => row.key === selected)
  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={240}>
        <LineChart
          data={rows}
          margin={{ top: 12, right: 16, bottom: 0, left: -8 }}
          onClick={(state) => {
            const row = rows[Number(state?.activeTooltipIndex)]
            if (row) onSelect(row.key)
          }}
        >
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="label" stroke="var(--text-muted)" fontSize={12} />
          <YAxis stroke="var(--text-muted)" fontSize={12} unit=" W" width={56} />
          <Tooltip
            contentStyle={CHART_TOOLTIP_STYLE}
            formatter={(value, _name, item) => [
              `${String(value)} W · ${formatRecordDate((item.payload as { day: string }).day)}`,
              'Record',
            ]}
          />
          <Line
            dataKey="watts"
            stroke={color}
            strokeWidth={2.5}
            dot={{ r: 4, fill: color }}
            activeDot={{ r: 6, fill: color }}
            isAnimationActive={CHART_ANIMATED}
            animationDuration={CHART_ANIMATION_MS}
          />
          {current && (
            <ReferenceDot
              x={current.label}
              y={current.watts}
              r={8}
              fill="none"
              stroke={color}
              strokeWidth={2.5}
            />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

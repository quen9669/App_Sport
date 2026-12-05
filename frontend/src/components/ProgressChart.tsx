// Heaviest set and estimated one-rep max of one exercise, session after session.
// Loaded on demand (React.lazy in ProgressSection), like the other charts.
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { ProgressPoint } from '../api/strength'
import { formatShortDate } from '../utils/format'

export default function ProgressChart({ points }: { points: ProgressPoint[] }) {
  const rows = points.map((point) => ({
    label: formatShortDate(point.date),
    max: point.max_weight_kg,
    e1rm: point.e1rm_kg,
  }))
  return (
    <div className="chart">
      <ResponsiveContainer width="100%" height={220}>
        <LineChart data={rows} margin={{ top: 8, right: 8, bottom: 0, left: -16 }}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="label" stroke="var(--text-muted)" fontSize={12} />
          <YAxis stroke="var(--text-muted)" fontSize={12} unit=" kg" />
          <Tooltip
            formatter={(value) => `${String(value)} kg`}
            contentStyle={{ background: 'var(--surface)', border: '1px solid var(--border)' }}
          />
          <Legend />
          <Line
            dataKey="max"
            name="Charge max"
            stroke="var(--series-1)"
            strokeWidth={2}
            dot
            connectNulls
            isAnimationActive={false}
          />
          <Line
            dataKey="e1rm"
            name="1 rép. max estimée"
            stroke="var(--series-2)"
            strokeWidth={2}
            strokeDasharray="5 4"
            dot={false}
            connectNulls
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

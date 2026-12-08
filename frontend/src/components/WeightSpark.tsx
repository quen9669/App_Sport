// Small curve of the heaviest load of an exercise, session after session (guide cards).
// Loaded on demand (React.lazy in TemplateGuide), like the other charts.
import { Line, LineChart, ResponsiveContainer, XAxis, YAxis } from 'recharts'

import type { ProgressPoint } from '../api/strength'
import { CHART_ANIMATED, CHART_ANIMATION_MS } from '../utils/chart'
import { formatShortDate } from '../utils/format'

export default function WeightSpark({ points }: { points: ProgressPoint[] }) {
  const rows = points.map((p) => ({ label: formatShortDate(p.date), kg: p.max_weight_kg }))
  return (
    <div className="weight-spark" role="img" aria-label="Courbe de la charge maximale par séance">
      <ResponsiveContainer width="100%" height={120}>
        <LineChart data={rows} margin={{ top: 22, right: 14, bottom: 0, left: 14 }}>
          <XAxis dataKey="label" stroke="var(--text-muted)" fontSize={11} tickLine={false} />
          <YAxis hide domain={['dataMin - 5', 'dataMax + 5']} />
          <Line
            dataKey="kg"
            stroke="var(--sport-strength)"
            strokeWidth={2.5}
            dot={{ r: 3.5, fill: 'var(--sport-strength)' }}
            label={{ position: 'top', fontSize: 11, fill: 'var(--text-muted)' }}
            isAnimationActive={CHART_ANIMATED}
            animationDuration={CHART_ANIMATION_MS}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

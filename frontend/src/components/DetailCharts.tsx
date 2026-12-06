// Altitude, pace (or speed) and heart rate along an activity. The three charts
// share their cursor (Recharts `syncId`): moving on one moves the others, and
// `onActive` tells the page which sample is under the finger, for the map dot.
// Loaded on demand (React.lazy in ActivityPage).
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import type { SportGroup } from '../api/activities'
import { formatPace, type SeriesRow } from '../utils/activity'
import { CHART_ANIMATED, CHART_ANIMATION_MS, CHART_TOOLTIP_STYLE } from '../utils/chart'
import { formatNumber } from '../utils/format'

interface Props {
  rows: SeriesRow[]
  sport: SportGroup
  byDistance: boolean // x axis in km (true) or in minutes (false)
  onActive: (index: number | null) => void
}

type Metric = 'altitude' | 'speed' | 'heartrate' | 'watts'

export default function DetailCharts({ rows, sport, byDistance, onActive }: Props) {
  // A curve stuck at 0 (indoor bike: no speed) is hidden, an empty chart says nothing.
  const has = (metric: Metric) => rows.some((row) => row[metric] !== null && row[metric] !== 0)
  const xLabel = (x: number) => (byDistance ? `${formatNumber(x)} km` : `${Math.round(x)} min`)
  const common = { rows, xLabel, onActive }
  return (
    <>
      {has('altitude') && (
        <ChartBlock title="Profil d’altitude" {...common}>
          {(props) => (
            <AreaChart {...props}>
              <defs>
                <linearGradient id="altitudeGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="var(--series-3)" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="var(--series-3)" stopOpacity={0.04} />
                </linearGradient>
              </defs>
              <Axes xLabel={xLabel} yLabel={(v) => `${Math.round(v)} m`} />
              <Tooltip
                labelFormatter={(x) => xLabel(Number(x))}
                formatter={(v) => [`${Math.round(Number(v))} m`, 'Altitude']}
                contentStyle={CHART_TOOLTIP_STYLE}
              />
              <Area
                dataKey="altitude"
                stroke="var(--series-3)"
                fill="url(#altitudeGrad)"
                connectNulls
                isAnimationActive={CHART_ANIMATED}
                animationDuration={CHART_ANIMATION_MS}
              />
            </AreaChart>
          )}
        </ChartBlock>
      )}
      {has('speed') && (
        <ChartBlock title={sport === 'run' ? 'Allure' : 'Vitesse'} {...common}>
          {(props) => (
            <LineChart {...props}>
              <Axes
                xLabel={xLabel}
                yLabel={(v) =>
                  sport === 'run' ? formatPace(v).replace(' /km', '') : `${Math.round(v)}`
                }
                // Pace: a smaller number is faster, so it is drawn higher.
                reversed={sport === 'run'}
              />
              <Tooltip
                labelFormatter={(x) => xLabel(Number(x))}
                formatter={(v) => [
                  sport === 'run' ? formatPace(Number(v)) : `${formatNumber(Number(v))} km/h`,
                  sport === 'run' ? 'Allure' : 'Vitesse',
                ]}
                contentStyle={CHART_TOOLTIP_STYLE}
              />
              <Line
                dataKey="speed"
                stroke="var(--series-1)"
                strokeWidth={2}
                dot={false}
                connectNulls
                isAnimationActive={CHART_ANIMATED}
                animationDuration={CHART_ANIMATION_MS}
              />
            </LineChart>
          )}
        </ChartBlock>
      )}
      {has('watts') && (
        <ChartBlock title="Puissance" {...common}>
          {(props) => (
            <LineChart {...props}>
              <Axes xLabel={xLabel} yLabel={(v) => `${Math.round(v)}`} />
              <Tooltip
                labelFormatter={(x) => xLabel(Number(x))}
                formatter={(v) => [`${Math.round(Number(v))} W`, 'Puissance']}
                contentStyle={CHART_TOOLTIP_STYLE}
              />
              <Line
                dataKey="watts"
                stroke="var(--series-4)"
                strokeWidth={2}
                dot={false}
                connectNulls
                isAnimationActive={CHART_ANIMATED}
                animationDuration={CHART_ANIMATION_MS}
              />
            </LineChart>
          )}
        </ChartBlock>
      )}
      {has('heartrate') && (
        <ChartBlock title="Fréquence cardiaque" {...common}>
          {(props) => (
            <LineChart {...props}>
              <Axes xLabel={xLabel} yLabel={(v) => `${Math.round(v)}`} />
              <Tooltip
                labelFormatter={(x) => xLabel(Number(x))}
                formatter={(v) => [`${Math.round(Number(v))} bpm`, 'FC']}
                contentStyle={CHART_TOOLTIP_STYLE}
              />
              <Line
                dataKey="heartrate"
                stroke="var(--series-2)"
                strokeWidth={2}
                dot={false}
                connectNulls
                isAnimationActive={CHART_ANIMATED}
                animationDuration={CHART_ANIMATION_MS}
              />
            </LineChart>
          )}
        </ChartBlock>
      )}
    </>
  )
}

interface ChartProps {
  data: SeriesRow[]
  syncId: string
  margin: { top: number; right: number; bottom: number; left: number }
  onMouseMove: (state: { activeTooltipIndex?: number | string | null }) => void
  onMouseLeave: () => void
}

function ChartBlock({
  title,
  rows,
  onActive,
  children,
}: {
  title: string
  rows: SeriesRow[]
  xLabel: (x: number) => string
  onActive: (index: number | null) => void
  children: (props: ChartProps) => React.ReactElement
}) {
  const props: ChartProps = {
    data: rows,
    syncId: 'activity', // same id on every chart: one shared cursor
    margin: { top: 8, right: 8, bottom: 0, left: -16 },
    onMouseMove: (state) => {
      const index = Number(state.activeTooltipIndex)
      onActive(Number.isInteger(index) ? index : null)
    },
    onMouseLeave: () => onActive(null),
  }
  return (
    <div className="chart">
      <h3>{title}</h3>
      <ResponsiveContainer width="100%" height={160}>
        {children(props)}
      </ResponsiveContainer>
    </div>
  )
}

function Axes({
  xLabel,
  yLabel,
  reversed = false,
}: {
  xLabel: (x: number) => string
  yLabel: (y: number) => string
  reversed?: boolean
}) {
  return (
    <>
      <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" vertical={false} />
      <XAxis
        dataKey="x"
        type="number"
        domain={['dataMin', 'dataMax']}
        tickFormatter={xLabel}
        stroke="var(--text-muted)"
        fontSize={12}
      />
      <YAxis
        domain={['auto', 'auto']}
        reversed={reversed}
        tickFormatter={yLabel}
        stroke="var(--text-muted)"
        fontSize={12}
      />
    </>
  )
}

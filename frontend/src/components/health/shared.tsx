// Pieces shared by the tabs of the Santé folder.
import { lazy, Suspense } from 'react'
import { Link } from 'react-router-dom'
import { type TrendPoint } from '../../utils/health'
import { hasData } from './format'

// Loaded on demand: Recharts is only downloaded when this page is opened.
const TrendChart = lazy(() => import('../TrendChart'))

export function Stat({ label, value }: { label: string; value: string | null }) {
  return (
    <div>
      <dt>{label}</dt>
      <dd>{value ?? '–'}</dd>
    </div>
  )
}

export function Chart(props: {
  points: TrendPoint[]
  name: string
  unit: string
  digits?: number
  smooth?: boolean
}) {
  if (!hasData(props.points)) return <p className="hint">Pas encore assez de données.</p>
  return (
    <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
      <TrendChart {...props} />
    </Suspense>
  )
}

/** Link to the goals page when a chart has no goal line yet. */
export function GoalHint({ kind }: { kind: string }) {
  return (
    <p className="hint">
      <Link to="/objectifs">Ajoute un objectif « {kind} »</Link> pour le voir sur ce graphique.
    </p>
  )
}

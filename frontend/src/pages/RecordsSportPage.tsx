// Detail of one sport: the records, how each one evolved (dots and medals),
// and the podium. For the bike, the power curve comes first.
import { lazy, Suspense, useMemo, useState } from 'react'
import { Link, Navigate, useParams } from 'react-router-dom'

import { fetchSportRecords, type RecordMetric, type RecordSport } from '../api/records'
import { SportIcon } from '../components/icons'
import { Podium } from '../components/records/RecordsCards'
import { useLoad } from '../hooks/useLoad'
import { formatNumber } from '../utils/format'
import {
  chartRows,
  formatRecordDate,
  formatRecordValue,
  inPeriod,
  isRecordSport,
  metricTitle,
  PERIODS,
  type PeriodId,
  progression,
  SPORT_INFO,
} from '../utils/records'

const EvolutionChart = lazy(() => import('../components/records/EvolutionChart'))
const PowerCurveChart = lazy(() => import('../components/records/PowerCurveChart'))

const DEFAULT_KEY: Partial<Record<RecordSport, string>> = { ride: 'ride:1200', run: 'run:5000' }

export default function RecordsSportPage() {
  const { sport } = useParams()
  if (!isRecordSport(sport)) return <Navigate to="/records" replace />
  return <SportDetail key={sport} sport={sport} />
}

function SportDetail({ sport }: { sport: RecordSport }) {
  const info = SPORT_INFO[sport]
  const { data, error } = useLoad(() => fetchSportRecords(sport), [sport])
  const metrics = useMemo(() => (data?.metrics ?? []).filter((m) => m.entries.length > 0), [data])
  const [chosenKey, setChosenKey] = useState<string | null>(null)
  const [chosenGroup, setChosenGroup] = useState<string | null>(null)
  const [period, setPeriod] = useState<PeriodId>('all')

  // Strength: pick an exercise first, then one of its measures.
  const groups = [...new Set(metrics.map((m) => m.group).filter((g): g is string => g !== null))]
  const group = groups.includes(chosenGroup ?? '') ? chosenGroup : (groups[0] ?? null)
  const choices = group === null ? metrics : metrics.filter((m) => m.group === group)
  // Opens on the record people look at first: 20 min of power, a 5 km.
  const metric =
    choices.find((m) => m.key === chosenKey) ??
    choices.find((m) => m.key === DEFAULT_KEY[sport]) ??
    choices[0]

  return (
    <div style={{ ['--sport-color' as string]: info.color }}>
      <p>
        <Link to="/records">‹ Mes records</Link>
      </p>
      <h1 className="record-title">
        <SportIcon sport={sport} size={28} />
        {info.label}
      </h1>
      {error !== null && (
        <p className="field-error" role="alert">
          Impossible de charger ces records.
        </p>
      )}
      {!data && error === null && <p className="hint">Chargement…</p>}
      {data && !metric && (
        <p className="hint">
          Pas encore de record dans ce sport : ils apparaissent dès les premières sorties.
        </p>
      )}
      {sport === 'ride' && metrics.length > 0 && metric && (
        <section className="card" aria-labelledby="curve-title">
          <h2 id="curve-title">Courbe de puissance</h2>
          <p className="hint">
            Ton meilleur pour chaque durée. Touche un point pour voir son évolution.
          </p>
          <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
            <PowerCurveChart
              metrics={metrics}
              selected={metric.key}
              onSelect={setChosenKey}
              color={info.color}
            />
          </Suspense>
        </section>
      )}
      {metric && (
        <section className="card" aria-labelledby="evolution-title">
          <h2 id="evolution-title">Évolution : {metricTitle(metric)}</h2>
          {groups.length > 0 && (
            <label>
              Exercice
              <select
                value={group ?? ''}
                onChange={(e) => {
                  setChosenGroup(e.target.value)
                  setChosenKey(null)
                }}
              >
                {groups.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </select>
            </label>
          )}
          {choices.length > 1 && (
            <Chips
              label="Record"
              items={choices.map((m) => ({ id: m.key, label: group ? m.label : metricTitle(m) }))}
              value={metric.key}
              onChange={setChosenKey}
            />
          )}
          <Chips
            label="Période"
            items={PERIODS.map((p) => ({ id: p.id, label: p.label }))}
            value={period}
            onChange={(id) => setPeriod(id as PeriodId)}
          />
          <Evolution metric={metric} period={period} color={info.color} />
        </section>
      )}
    </div>
  )
}

function Evolution({
  metric,
  period,
  color,
}: {
  metric: RecordMetric
  period: PeriodId
  color: string
}) {
  const rows = useMemo(() => {
    const months = PERIODS.find((p) => p.id === period)?.months ?? null
    return inPeriod(chartRows(metric), months)
  }, [metric, period])
  const year = progression(metric, 12)
  const best = metric.best
  return (
    <>
      {best && (
        <p className="record-summary">
          Record : <b>{formatRecordValue(metric.kind, best.value)}</b> le{' '}
          {formatRecordDate(best.day)}
          {year && (
            <span className={year.delta > 0 ? 'trend-up' : 'trend-flat'}>
              {year.delta > 0
                ? ` ▲ ${formatNumber(year.percent)} % sur 12 mois`
                : ' = pas de nouveau record sur 12 mois'}
            </span>
          )}
        </p>
      )}
      {rows.length < 2 ? (
        <p className="hint">Pas assez de sorties sur cette période pour tracer une courbe.</p>
      ) : (
        <Suspense fallback={<p className="hint">Chargement du graphique…</p>}>
          <EvolutionChart metric={metric} rows={rows} color={color} />
        </Suspense>
      )}
      <h3>Podium</h3>
      <Podium entries={metric.entries} kind={metric.kind} />
    </>
  )
}

function Chips({
  label,
  items,
  value,
  onChange,
}: {
  label: string
  items: { id: string; label: string }[]
  value: string
  onChange: (id: string) => void
}) {
  return (
    <div className="record-chips" role="group" aria-label={label}>
      {items.map((item) => (
        <button
          key={item.id}
          type="button"
          className={item.id === value ? 'chip chip--on' : 'chip'}
          aria-pressed={item.id === value}
          onClick={() => onChange(item.id)}
        >
          {item.label}
        </button>
      ))}
    </div>
  )
}

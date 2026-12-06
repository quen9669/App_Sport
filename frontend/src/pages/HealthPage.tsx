// "Santé" folder: one page per tab (see navigation.ts). The summary shows one
// tile per measure with a mini chart, each opening its tab; the tabs hold the
// cards and charts: activity (sleep, resting HR, HRV, training load, intensity
// minutes, steps, floors), weight, the smoke-free counters and the long-term
// overview (Longévité).
import { useState } from 'react'
import {
  fetchHealthMetrics,
  fetchIntensityMinutes,
  fetchStepsAndFloors,
  fetchTrainingLoad,
} from '../api/health'
import { useLoadWhen } from '../hooks/useLoad'
import LongevitySection from '../components/LongevitySection'
import SmokeFreeSection from '../components/SmokeFreeSection'
import type { HealthSection } from '../navigation'
import { SummaryTiles } from '../components/health/SummaryTiles'
import {
  SleepSection,
  RecoverySection,
  WeightSection,
  DaysTable,
} from '../components/health/BodySections'
import {
  LoadSection,
  IntensitySection,
  StepsSection,
  FloorsSection,
} from '../components/health/ActivitySections'

// The line under the title, so each tab says what it holds.
const SUBTITLES: Record<HealthSection, string> = {
  resume: 'Tes 7 derniers jours en un coup d’œil',
  activite: 'Sommeil, récupération, charge d’entraînement, intensité, pas et étages',
  poids: 'Tes pesées Garmin et celles saisies dans l’app',
  tabac: 'Tes jours sans cigarette',
  longevite: 'Les leviers de ta santé sur le long terme',
}

const PERIODS = [7, 30, 90] as const

type Period = (typeof PERIODS)[number]

export default function HealthPage({ section = 'resume' }: { section?: HealthSection }) {
  // The summary looks at the last week; the other tabs start on a month.
  const [period, setPeriod] = useState<Period>(section === 'resume' ? 7 : 30)
  // Each tab only asks the backend for what it shows.
  const needs = {
    // These two tabs load their own data.
    metrics: section !== 'tabac' && section !== 'longevite',
    load: section === 'resume' || section === 'activite',
    intensity: section === 'resume' || section === 'activite',
    steps: section === 'resume' || section === 'activite',
  }

  const { data: metrics, error: metricsError } = useLoadWhen(
    needs.metrics,
    () => fetchHealthMetrics(period),
    [period],
  )
  const { data: load, error: loadError } = useLoadWhen(needs.load, fetchTrainingLoad)
  const { data: intensity, error: intensityError } = useLoadWhen(
    needs.intensity,
    fetchIntensityMinutes,
  )
  const { data: steps, error: stepsError } = useLoadWhen(needs.steps, fetchStepsAndFloors)
  // The first failed load names itself.
  const error =
    (
      [
        [metricsError, 'Impossible de charger les données de santé.'],
        [loadError, 'Impossible de charger la charge d’entraînement.'],
        [intensityError, 'Impossible de charger les minutes d’intensité.'],
        [stepsError, 'Impossible de charger les pas et les étages.'],
      ] as const
    ).find(([failure]) => failure)?.[1] ?? null

  const days = metrics?.days ?? []

  return (
    <>
      <h1>Santé</h1>
      <p className="subtitle">{SUBTITLES[section]}</p>

      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}

      {/* The summary always covers 7 days; the smoke-free and longevity tabs have their own. */}
      {section !== 'resume' && section !== 'tabac' && section !== 'longevite' && (
        <div className="segmented" role="group" aria-label="Période">
          {PERIODS.map((value) => (
            <button
              key={value}
              type="button"
              className="secondary"
              aria-pressed={period === value}
              onClick={() => setPeriod(value)}
            >
              {value} jours
            </button>
          ))}
        </div>
      )}

      {section === 'resume' && (
        <SummaryTiles days={days} load={load} intensity={intensity} steps={steps} />
      )}
      {/* One page for the body's "form": sleep and recovery first, then the activity. */}
      {section === 'activite' && (
        <>
          {metrics && <SleepSection metrics={metrics} />}
          <RecoverySection days={days} />
          {load && <LoadSection load={load} />}
          {intensity && <IntensitySection intensity={intensity} />}
          {steps && <StepsSection steps={steps} days={days} />}
          {steps && <FloorsSection steps={steps} />}
          <DaysTable days={days} />
        </>
      )}
      {section === 'poids' && <WeightSection days={days} />}
      {section === 'tabac' && <SmokeFreeSection />}
      {section === 'longevite' && <LongevitySection />}
    </>
  )
}

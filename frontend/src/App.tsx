// Root component: the app frame (menu in 3 folders, see navigation.ts) and the
// page matching the current URL.
import { lazy, Suspense, useEffect } from 'react'
import { Navigate, Route, Routes, useParams } from 'react-router-dom'

import AppShell from './components/AppShell'
import AuthGate from './components/AuthGate'
import PageSkeleton from './components/Skeleton'
import { isHealthSection } from './navigation'
import HomePage from './pages/HomePage'

// Every page except the landing one is its own file, downloaded when first opened
// (the app opens faster; the service worker keeps them for offline use).
// The map pages need Leaflet: also loaded only when opened.
const CoachPage = lazy(() => import('./pages/CoachPage'))
const GoalsPage = lazy(() => import('./pages/GoalsPage'))
const HealthPage = lazy(() => import('./pages/HealthPage'))
const MonitoringPage = lazy(() => import('./pages/MonitoringPage'))
const ExportPage = lazy(() => import('./pages/ExportPage'))
const PlacesPage = lazy(() => import('./pages/PlacesPage'))
const PlanPage = lazy(() => import('./pages/PlanPage'))
const ProfilePage = lazy(() => import('./pages/ProfilePage'))
const RacePage = lazy(() => import('./pages/RacePage'))
const SourcesPage = lazy(() => import('./pages/SourcesPage'))
const RecordsPage = lazy(() => import('./pages/RecordsPage'))
const StrengthPage = lazy(() => import('./pages/StrengthPage'))
const MapPage = lazy(() => import('./pages/MapPage'))
const ActivityPage = lazy(() => import('./pages/ActivityPage'))
const StrengthSessionPage = lazy(() => import('./pages/StrengthSessionPage'))
const RecordsSportPage = lazy(() => import('./pages/RecordsSportPage'))

const pageLoaders = [
  () => import('./pages/CoachPage'),
  () => import('./pages/GoalsPage'),
  () => import('./pages/HealthPage'),
  () => import('./pages/MonitoringPage'),
  () => import('./pages/ExportPage'),
  () => import('./pages/PlacesPage'),
  () => import('./pages/PlanPage'),
  () => import('./pages/ProfilePage'),
  () => import('./pages/RacePage'),
  () => import('./pages/SourcesPage'),
  () => import('./pages/RecordsPage'),
  () => import('./pages/StrengthPage'),
  () => import('./pages/MapPage'),
  () => import('./pages/ActivityPage'),
  () => import('./pages/StrengthSessionPage'),
  () => import('./pages/RecordsSportPage'),
]

// Once the first page is shown and the browser is idle, download the other pages' code
// in the background (one at a time): opening them later is then instant.
function useWarmPages() {
  useEffect(() => {
    let cancelled = false
    const idle = window.requestIdleCallback ?? ((cb: () => void) => window.setTimeout(cb, 1500))
    idle(async () => {
      for (const load of pageLoaders) {
        if (cancelled) return
        await load().catch(() => undefined) // offline: the page loads normally when opened
      }
    })
    return () => {
      cancelled = true
    }
  }, [])
}

function Lazy({ page }: { page: React.ReactNode }) {
  return <Suspense fallback={<PageSkeleton />}>{page}</Suspense>
}

/** /sante/data, /sante/poids...: an unknown section goes back to the summary. */
function HealthSection() {
  const { section } = useParams()
  // Sleep, recovery and load now live in the Data tab: old bookmarks still work.
  if (section === 'sommeil' || section === 'recuperation' || section === 'activite') {
    return <Navigate to="/sante/data" replace />
  }
  if (!isHealthSection(section)) return <Navigate to="/sante" replace />
  return <Lazy page={<HealthPage section={section} />} />
}

export default function App() {
  useWarmPages()
  return (
    <AuthGate>
      <AppShell>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/activites" element={<Lazy page={<MapPage />} />} />
          {/* The old address of the map, kept so a bookmark still works. */}
          <Route path="/carte" element={<Navigate to="/activites" replace />} />
          <Route path="/activites/:id" element={<Lazy page={<ActivityPage />} />} />
          <Route path="/muscu" element={<Lazy page={<StrengthPage />} />} />
          <Route path="/muscu/:id" element={<Lazy page={<StrengthSessionPage />} />} />
          <Route path="/course" element={<Lazy page={<RacePage />} />} />
          <Route path="/records" element={<Lazy page={<RecordsPage />} />} />
          <Route path="/records/:sport" element={<Lazy page={<RecordsSportPage />} />} />
          <Route path="/objectifs" element={<Lazy page={<GoalsPage />} />} />
          <Route path="/sante" element={<Lazy page={<HealthPage section="resume" />} />} />
          <Route path="/sante/:section" element={<HealthSection />} />
          {/* A key per coach: switching page starts from a fresh screen. */}
          <Route
            path="/coach"
            element={<Lazy page={<CoachPage key="training" coach="training" />} />}
          />
          <Route
            path="/longevite"
            element={<Lazy page={<CoachPage key="longevity" coach="longevity" />} />}
          />
          <Route path="/plan" element={<Lazy page={<PlanPage />} />} />
          <Route path="/profil" element={<Lazy page={<ProfilePage />} />} />
          <Route path="/sources" element={<Lazy page={<SourcesPage />} />} />
          <Route path="/lieux" element={<Lazy page={<PlacesPage />} />} />
          <Route path="/monitoring" element={<Lazy page={<MonitoringPage />} />} />
          <Route path="/export" element={<Lazy page={<ExportPage />} />} />
        </Routes>
        <p className="disclaimer">
          Cette application donne des conseils d’entraînement, pas un avis médical.
        </p>
      </AppShell>
    </AuthGate>
  )
}

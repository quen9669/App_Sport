// "Ma semaine" (home page of the Entraînement folder): the week's goal rings,
// its numbers in tiles, today's session of the plan, the week's sessions and the
// quick weigh-in.
import { useState } from 'react'
import { Link } from 'react-router-dom'

import {
  fetchWeekProgress,
  setActivityCategory,
  setActivityHidden,
  type Category,
  type WeekActivity,
  type WeekProgress,
} from '../api/goals'
import { fetchTrainingLoad } from '../api/health'
import { ApiError } from '../api/http'
import { fetchHealth } from '../api/system'
import ActivityCalendar from '../components/ActivityCalendar'
import ActivityTable from '../components/ActivityTable'
import GoalRing from '../components/GoalRing'
import QuickWeight from '../components/QuickWeight'
import TodayPlan from '../components/TodayPlan'
import { useLoad } from '../hooks/useLoad'
import {
  CATEGORY_LABELS,
  formatDayTime,
  formatDuration,
  formatNumber,
  formatShortDate,
} from '../utils/format'
import { weekTotals } from '../utils/week'

const CATEGORIES: Category[] = ['strength', 'cardio', 'transport', 'other']

export default function HomePage() {
  // undefined = current week; otherwise an ISO week such as "2026-W41".
  const [week, setWeek] = useState<string | undefined>(undefined)
  const [actionError, setError] = useState<string | null>(null)

  // The backend check: only a failure is shown (a banner), success stays quiet.
  const { error: healthError } = useLoad(fetchHealth)
  // The training load of the last weeks, for the "Charge" tile (not essential: "–" without it).
  const { data: load } = useLoad(fetchTrainingLoad)
  // Reload the week whenever the selected week changes.
  const {
    data: progress,
    error: weekError,
    replace: setProgress,
  } = useLoad(() => fetchWeekProgress(week), [week])
  const error = actionError ?? (weekError ? 'Impossible de charger la semaine.' : null)

  function goToWeek(target: string | undefined) {
    setError(null) // an old action error belongs to the week it happened in
    setWeek(target)
  }

  async function changeCategory(activity: WeekActivity, category: Category) {
    try {
      // Picking the automatic category again removes the manual correction.
      await setActivityCategory(
        activity.id,
        category === activity.automatic_category ? null : category,
      )
      setProgress(await fetchWeekProgress(week))
      setError(null)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Le backend ne répond pas.')
    }
  }

  async function toggleHidden(activity: WeekActivity) {
    try {
      await setActivityHidden(activity.id, !activity.hidden)
      setProgress(await fetchWeekProgress(week))
      setError(null)
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Le backend ne répond pas.')
    }
  }

  const totals = progress ? weekTotals(progress.activities) : null
  const weekLoad = load?.weeks.find((w) => w.week === progress?.week)

  return (
    <>
      <h1>Ma semaine</h1>
      {healthError && (
        <p className="banner banner--error" role="alert">
          Backend injoignable : vérifie que l’app tourne sur le PC.
        </p>
      )}

      <section aria-labelledby="week-title">
        <div className="week-header">
          <button
            type="button"
            className="secondary"
            aria-label="Semaine précédente"
            disabled={!progress}
            onClick={() => goToWeek(progress?.previous_week)}
          >
            ‹
          </button>
          <h2 id="week-title">
            {progress
              ? `Semaine du ${formatShortDate(progress.monday)} au ${formatShortDate(progress.sunday)}`
              : 'Ma semaine'}
          </h2>
          <button
            type="button"
            className="secondary"
            aria-label="Semaine suivante"
            disabled={!progress}
            onClick={() => goToWeek(progress?.next_week)}
          >
            ›
          </button>
        </div>

        {error && (
          <p className="field-error" role="alert">
            {error}
          </p>
        )}

        {progress && progress.goals.length === 0 && (
          <p className="hint">
            Aucun objectif actif. <Link to="/objectifs">Définis tes objectifs</Link>, par exemple 3
            séances de musculation et 3 de cardio par semaine.
          </p>
        )}
        <div className="home-bento-top">
          <TodayPlan />
          {progress && progress.goals.length > 0 && (
            <div className="card rings">
              {progress.goals.map((item) => (
                <GoalRing key={item.goal.id} progress={item} />
              ))}
            </div>
          )}
        </div>

        {totals && (
          <dl className="tiles">
            <Tile label="Séances" value={String(totals.sessions + countedSessions(progress))} />
            <Tile label="Distance" value={formatNumber(totals.distanceKm)} unit="km" />
            <Tile label="Temps actif" value={formatDuration(totals.activeSeconds)} />
            <Tile label="Charge" value={weekLoad ? String(Math.round(weekLoad.load)) : '–'} />
          </dl>
        )}
      </section>

      <div className="home-bento-bottom">
        <ActivityCalendar />
        <section className="card home-weight-card" aria-labelledby="weight-title">
          <h2 id="weight-title">Poids</h2>
          <QuickWeight />
          <p className="hint">
            <Link to="/profil">Voir la courbe et mon profil</Link>
          </p>
        </section>
      </div>

      {progress && (
        <section className="card" aria-labelledby="sessions-title">
          <h2 id="sessions-title">Séances de la semaine</h2>
          {progress.activities.length === 0 && progress.sessions.length === 0 && (
            <p className="hint">Aucune séance pour l’instant.</p>
          )}
          {progress.activities.length > 0 && (
            <ActivityTable
              rows={progress.activities}
              label="Séances de la semaine"
              rowClass={(activity) => (activity.hidden ? 'row--hidden' : undefined)}
              extra={[
                {
                  header: 'Catégorie',
                  cell: (activity) => (
                    <CategoryCell
                      activity={activity}
                      onCategory={(category) => void changeCategory(activity, category)}
                      onToggleHidden={() => void toggleHidden(activity)}
                    />
                  ),
                },
              ]}
            />
          )}
          {progress.sessions.length > 0 && (
            <>
              <h3>Musculation saisie</h3>
              <ul className="activity-list">
                {progress.sessions.map((session) => (
                  <li key={session.id}>
                    <div>
                      <strong>{session.exercises.join(', ')}</strong>
                      <span className="hint">
                        {' '}
                        {formatDayTime(session.performed_at)} · {session.set_count} série
                        {session.set_count > 1 ? 's' : ''}
                      </span>
                    </div>
                    {!session.counted && <span className="hint">Déjà comptée via la montre</span>}
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
    </>
  )
}

/** One number of the week, Garmin style: a small label over a big value. */
function Tile({ label, value, unit }: { label: string; value: string; unit?: string }) {
  return (
    <div className="tile">
      <dt>{label}</dt>
      <dd>
        {value}
        {unit && <span className="tile-unit"> {unit}</span>}
      </dd>
    </div>
  )
}

/** Typed gym sessions not already recorded by the watch count as sessions too. */
function countedSessions(progress: WeekProgress | null): number {
  return progress ? progress.sessions.filter((session) => session.counted).length : 0
}

/** Category picker, plus the duplicate/hidden badges and the hide button. */
function CategoryCell({
  activity,
  onCategory,
  onToggleHidden,
}: {
  activity: WeekActivity
  onCategory: (category: Category) => void
  onToggleHidden: () => void
}) {
  return (
    <span className="category-cell">
      {/* A correction is one tap on the list, a second one on the new category. */}
      <select
        aria-label={`Catégorie de ${activity.name}`}
        value={activity.category}
        onChange={(event) => onCategory(event.target.value as Category)}
      >
        {CATEGORIES.map((category) => (
          <option key={category} value={category}>
            {CATEGORY_LABELS[category]}
            {category === activity.automatic_category ? ' (auto)' : ''}
          </option>
        ))}
      </select>
      {/* Garmin and Strava may both have this session: let the user pick. */}
      {activity.possible_duplicate && !activity.hidden && (
        <span className="badge">Doublon possible</span>
      )}
      {activity.hidden && <span className="badge">Masquée</span>}
      {(activity.possible_duplicate || activity.hidden) && (
        <button
          type="button"
          className="secondary"
          aria-label={`${activity.hidden ? 'Réafficher' : 'Masquer'} ${activity.name}`}
          onClick={onToggleHidden}
        >
          {activity.hidden ? 'Réafficher' : 'Masquer'}
        </button>
      )}
    </span>
  )
}

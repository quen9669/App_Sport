// The plan calendar in a real browser: the programme exported by the real backend, and a
// session of today (faked answers) ticked off, moved and sent to the watch.
import { expect, test } from '@playwright/test'

import { openTab } from './nav'

test('the ski programme is in the real database and exports as .ics', async ({ request }) => {
  const answer = await request.get('http://localhost:8000/api/coach/plans/calendar.ics')
  expect(answer.ok()).toBe(true)
  const body = await answer.text()
  expect(body).toContain('BEGIN:VCALENDAR')
  expect(body).toContain('SUMMARY:🎿') // the ski week-ends
  expect(body).toContain('SUMMARY:🏋️ Renfo A') // a gym session, with its emoji
  expect(body.match(/BEGIN:VEVENT/g)?.length).toBeGreaterThanOrEqual(64)
})

test('Mon plan: today’s session is ticked off and sent to the watch', async ({ page }) => {
  const today = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Luxembourg' })
  const monday = new Date(`${today}T00:00:00Z`)
  monday.setUTCDate(monday.getUTCDate() - ((monday.getUTCDay() + 6) % 7))
  let session: Record<string, unknown> = {
    day: today,
    kind: 'strength',
    title: 'Renfo A test',
    duration_min: 50,
    intensity: '',
    details: '',
    why: 'Quads',
    travel: 'Contre un mur.',
    exercises: [
      { name: 'Hip thrust', sets: 4, reps: 10, duration_s: null, weight_kg: null, rest_s: 60 },
    ],
  }
  const plan = () => ({
    id: 950,
    coach: 'training',
    week_start: monday.toISOString().slice(0, 10),
    summary: 'Semaine test',
    status: 'accepted',
    sessions: [session],
  })
  await page.route('**/api/coach/plans/range*', (route) =>
    route.fulfill({ json: { plans: [plan()], pace_targets: {} } }),
  )
  await page.route('**/api/coach/plans/950/sessions/0/garmin', (route) => {
    session = { ...session, garmin: { workout_id: 1, sent_at: `${today}T08:00:00Z` } }
    return route.fulfill({ json: plan() })
  })
  await page.route('**/api/coach/plans/950/sessions/0', (route) => {
    session = { ...session, done: true }
    return route.fulfill({ json: plan() })
  })

  await page.goto('/')
  await openTab(page, 'Coach', 'Mon plan')
  const detail = page.getByRole('article', { name: 'Renfo A test' })
  await expect(detail.getByText('Hip thrust : 4 × 10')).toBeVisible()
  await expect(detail.getByText(/Version déplacement : Contre un mur/)).toBeVisible()
  await detail.getByRole('button', { name: 'Envoyer sur ma Garmin' }).click()
  await expect(detail.getByText(/Sur ta Garmin/)).toBeVisible()
  await detail.getByRole('button', { name: '✓ Marquer comme fait' }).click()
  await expect(detail.getByText('✓ Fait')).toBeVisible()
})

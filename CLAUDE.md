# CLAUDE.md

## Independent project

Owner's decision (2026-11-24): this project no longer follows any outside "référentiel". Its rules are the ones written in this file, nothing else. Old mentions of R-xx / SPT-xx in code comments are history only. Do not ask the owner about the référentiel.

Project memo for anyone (human or AI) working on this repository. Keep it up to date at each phase.

## What this is

A single-user sport app (PWA for PC and Android) that ingests Strava activities and Garmin health data,
tracks weekly goals, shows an activity map, predicts race times and offers two AI coaches.
Full product spec: kept outside the repo; roadmap and phases in `docs/roadmap.md`.

The owner is learning Python, React and GitHub: **comment code generously** (explain the *why*),
keep functions short, and explain important choices in PR descriptions.

## Stack

- **Backend** (`backend/`): Python 3.12+, `uv`, FastAPI, Pydantic v2, pydantic-settings,
  SQLAlchemy 2.x + Alembic (SQLite, PostgreSQL-compatible), httpx (sync client), cryptography (Fernet).
  APScheduler 3 (in-process scheduled syncs), garminconnect (unofficial Garmin library).
- **Frontend** (`frontend/`): React 19, Vite, TypeScript strict, `vite-plugin-pwa`, react-router,
  Recharts (lazy-loaded with `React.lazy`). Coming later: react-leaflet (OpenStreetMap).
- **Tests**: pytest + pytest-asyncio; Vitest + Testing Library; Playwright (E2E, desktop + Pixel 7).
- **Quality**: ruff (lint + format) and mypy `--strict` for Python; oxlint + Prettier + `tsc` for TS.

## Commands (run from the repo root, in WSL2 or Linux)

| Command | What it does |
|---|---|
| `make install` | Install all dependencies, create `.env` from `.env.example` if missing |
| `make dev` | Backend on :8000 (docs at `/docs`) + frontend on :5173 |
| `make test` | Backend and frontend unit tests |
| `make test-e2e` | Playwright E2E (run `make e2e-install` once first) |
| `make lint` / `make format` / `make typecheck` | Quality checks / auto-format / types |
| `make check` | Everything CI runs (except E2E) |
| `make db-upgrade` | Apply Alembic migrations (also run by `make dev-backend`) |
| `make db-revision m="..."` | Autogenerate a migration after changing a model |
| `make seed` / `make seed-clear` | Create / remove a year of synthetic data (`source="synthetic"`) |
| `make set-password` | Choose the app password (Argon2 fingerprint written to `.env`) |
| `make prod` | Build the interface and run one production server on 127.0.0.1:8000 |
| `make autostart` / `make autostart-off` / `make prod-restart` | Windows: start `make prod` at each log-on / stop that / restart it (phase 6b) |

Single backend test: `cd backend && uv run pytest tests/test_health.py -k ok`.
Single frontend test: `cd frontend && npx vitest run src/App.test.tsx`.
Use an existing Chromium for E2E: `PLAYWRIGHT_CHROMIUM_PATH=/path/to/chrome make test-e2e`.

## Conventions

- Code, identifiers, comments and commits in **English**; UI text and coach answers in **French**.
- Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `build:`, `ci:`), one per logical step.
- One branch and one PR per phase; CI must be green before merging.
- Backend layers: `app/api` (thin routes: no `select()` or ORM calls; a plain repository read/CRUD call is fine, anything with logic goes in a service) → `app/services` (logic) → `app/repositories` (DB access);
  `app/integrations/<source>` holds external API clients (HTTP only, no DB).
- DB: SI units, UTC datetimes (`UTCDateTime`), upserts keyed on `(source, external_id)` for idempotency,
  raw API JSON kept in `raw_payload`. Every model change needs a migration (`tests/test_migrations.py`).
- External APIs are never called in tests: use `respx` and the fakes in `tests/fixtures/`.
- Injected `now`/`sleep` callables keep time-dependent code (quotas, token expiry) testable.
- All routes under `/api`. Response shapes are Pydantic models; frontend mirrors them in `src/api/<domain>.ts` (shared plumbing in `http.ts`). Screens load data with `useLoad` / `useLoadWhen` (`src/hooks/useLoad.ts`), never a hand-written `useEffect` + `cancelled`.
- Settings only via `app.config.get_settings()`; never read `os.environ` directly.
- Timezone `Europe/Luxembourg`, metric units; store datetimes in UTC.

## Security rules (non-negotiable)

- Never commit `.env`, tokens, databases or exported health data (see `.gitignore`).
- Never log secrets: logging goes through `SecretRedactingFilter` (`app/logging_config.py`).
- OAuth tokens are stored encrypted (`app/services/crypto.py`, key `TOKEN_ENCRYPTION_KEY`).
- No third-party telemetry or trackers.

## Architecture decisions

See `docs/adr/`. Current: `0001-stack.md`. Data model: `docs/data-model.md`.

## Ingestion (phase 1)

Health sources implement `HealthDataProvider` (`app/integrations/health/provider.py`):
`GarminConnectProvider` (unofficial lib, imported lazily, errors → `HealthProviderError`, sync marked
failed, app unaffected) and `FileImportProvider` (CSV template in `docs/templates/`, Garmin export
`*_sleepData.json`). Everything is stored through `services/health_sync.store_batch` (upserts,
plausibility bounds in `validation.py`). Jobs outside requests live in `services/jobs.py`; the
scheduler (`app/scheduler.py`) runs them every `SYNC_INTERVAL_HOURS` and is disabled in tests.

### Strava sync

`app/services/strava_sync.py`, one run = new activities (7-day overlap) → a few history pages
(cursor `strava_backfill` in `sync_cursor`) → missing streams. Quotas: `integrations/strava/rate_limit.py`
waits for the next 15-min window, stops the run as `partial` near the daily limit.

## Goals and categories (phase 2)

- `app/services/classification.py` is the single place mapping Strava `sport_type` to
  strength / cardio / other. Group classes (`Workout`, `Crossfit`, `HighIntensityIntervalTraining`)
  count as strength (owner's decision). `Activity.category_override` (manual) always wins and is never
  touched by syncs; `effective_category()` is what every count must use.
- Category `transport` ("Déplacement", owner's decision): walks (Strava `Walk`, Garmin `walking`...)
  and outdoor rides under 5 km. Counts in no session, minute or distance goal, but still in the
  training load. Use `activity_automatic_category(activity)`: the rule needs the distance.
- Weeks are ISO weeks (Monday-Sunday) in `APP_TIMEZONE`: `app/services/weeks.py` converts local
  boundaries to UTC separately, so DST weeks are 167/169 h. Labels look like `2026-W42`.
- `app/services/goals.py` computes progress; only `active` goals overlapping the week count.
- Validation bounds live in the Pydantic models (`app/api/profile.py`, `app/api/goals.py`) and are
  mirrored in `frontend/src/utils/bounds.ts`: change both together.
- `body_metric` has one row per day (upsert on `measured_on`) and a `source` column so `make seed`
  weigh-ins can be removed without touching manual ones.
- Goal period (`goal.period`, "week" total or "day" = average of the week's days with data, owner's request 2026-12-05): only goals read from the watch's daily summary (`DAILY_KINDS`: steps, floors, intensity minutes) can be per day; steps and floors default to day, the rest to week. Bounds depend on the period (`TARGET_BOUNDS` / `DAILY_TARGET_BOUNDS`, mirrored in `bounds.ts`). Santé chart target lines convert (x7 or /7) with `_goal_target`. The period is chosen at creation (to change it, delete and recreate).
- Frontend tests use `src/test/fakeBackend.ts` (fake `fetch` by "METHOD /path").
- Typed strength sessions (`strength_session` / `strength_set`, `app/api/strength.py`) count for
  strength and minute goals only when not already recorded on Strava: linked by `activity_id`, or
  a strength activity within 3 h (`app/services/strength.py`). Never count both.
- History and streak: `weeks_history()` loads a whole period in 3 queries; the current week never
  breaks the streak. "Done" goals still count for past weeks, paused ones never do.
- Exercise catalogue (`services/exercises.py`, ~70 French exercises): each has a tip and two demo photos (start/end, free-exercise-db, public domain) in `frontend/public/exercises/<media>/{0,1}.webp`, shown alternating by `ExerciseDemo`. Never rename an entry (sets store the name as text). `GET /api/strength/unlogged` lists watch strength sessions of the last 60 days with no typed sets; "Ajouter les exercices" on the Muscu page opens the same form linked to the activity (`activity_id`), so it counts once. For Garmin activities the sets the watch recorded (reps, weight; `GET /api/strength/unlogged/{id}/garmin-sets`, `integrations/health/garmin_strength.py`, field names unverified on real data) are pre-filled and FRANKS only names each exercise (`GarminSetsForm`); set duration and rest come along (`strength_set.duration_s/rest_s`).
- Session detail `/muscu/:id` (`StrengthSessionPage`): totals, body map (`react-body-highlighter`, lazy `MuscleMap`) and muscles per exercise. Muscles live in `MUSCLES` (`services/exercises.py`, by demo folder; codes = the library's, French names in `utils/muscles.ts`); a free-typed exercise has none.
- Muscu page also has: `ExercisePicker` (category buttons, A-Z, photo per exercise; used by the form and `GarminSetsForm`), `ProgressSection` (`GET /api/strength/progress`: per exercise, per session heaviest set, Epley 1RM, volume), and `NextSessionCard` (goal buttons or free text -> question handed to the training coach through `utils/strengthGoals.ts`; `CoachPage` sends it in a new conversation). The coach has `get_strength_progress` and `get_exercise_catalogue` (prompt `training-v4`, shoulder: cautious, never medical advice, physio if pain; eval scenario `strength_shoulder`).
- Saved sessions are editable (`SessionEditor`, PUT replaces the session; opened from `/muscu/:id` or `?modifier=1`); `ExerciseThumb` shows the photo next to an exercise name. Sources page = `Governance` tiles (freshness, last 30 runs per source: successes, rows imported, run strip; one "what to do" line), no colour legend. Lieux = one card per place, edit form folded.
- The gym draft lives in `localStorage` (`src/utils/strengthDraft.ts`) until "Terminer la séance".
- Chart series colors are CSS variables `--series-1..4` mapped to charter tokens (see Interface); legend and labels stay in text colors.

## Garmin activities, health screen, load (phase 3a)

- Garmin Connect is the **main activity source**; Strava only complements it (owner's decision).
  `services/garmin_activity_sync.py` mirrors the Strava sync (new pages, offset-paged history with
  cursor `garmin_activities_backfill`, missing details). Mapping in
  `integrations/health/garmin_activities.py` (field names from `garminconnect`, unverified on real data).
- `services/dedupe.py` runs after both syncs: Strava rows that duplicate a Garmin row get
  `duplicate_status="confirmed"` and are excluded by `activities_repo.not_duplicate()`; "possible"
  ones stay visible. `hidden` (manual) is never touched by syncs and never counted. Every new list or
  count of activities must use `activities_repo.activities_between()` (or `not_duplicate()`) and skip
  `hidden`.
- Training load: `services/training_load.py` (Banister TRIMP, else minutes × effort per category);
  no ACWR before 5 weeks of history. Max HR: profile, else the highest activity `max_heartrate`
  of the last year (120-230 bpm, hidden and duplicates skipped), else 220 - age. Health series: `services/health_dashboard.py` (one row per day,
  Garmin preferred over other sources). Routes in `api/dashboards.py`; page `HealthPage` (`/sante`,
  one tab per `section`, see "Interface" below).
- Weight: Garmin weigh-ins (`get_body_composition`, grams, a year looked back at each sync) go to
  `body_metric` with `source="garmin"`, never over a weigh-in typed in the app. The Santé page
  carries the last weigh-in forward until the next one (owner's choice: no smoothing, no invented values).
- Goal kinds `training_load` (points, per-activity load from `training_load.activity_load`) and
  `intensity_minutes` (Garmin daily `moderateIntensityMinutes` + 2 × `vigorousIntensityMinutes`,
  summed per week by `health_dashboard.weekly_intensity`). Their targets are drawn as a dashed line
  on the Santé charts (`WeeklyBarChart`); `/api/intensity-minutes` serves the weekly series.
- Steps and floors (owner's request): `daily_health.steps` / `floors_ascended` / `floors_descended`
  (Garmin `totalSteps`, `floorsAscended`, `floorsDescended`, floors rounded; old days refilled from
  `raw_payload` by the migration). `health_dashboard.weekly_steps`; `/api/steps-floors`. Goal kinds
  `steps` (a DAILY target: the week's average day of the days with data must reach it) and `floors`
  (floors climbed per week). Santé cards "Pas" (one bar per day) and "Étages" (per week).

## Streak calendar (Ma semaine)

- `services/activity_calendar.py` + `GET /api/activity-calendar`: weeks in a row with at least one activity (hidden never count; walks count, other transport does not; the current week can't break it) and the last 30 days. Card `ActivityCalendar`: this week's days with pictograms, then a week x day table of dots (size = duration).

## Map and activity detail (phase 3b)

- `/api/map/routes` (`services/activity_map.py`): filters (sport group run/ride/strength/other,
  days, km), only routes intersecting `bbox` are sent, simplified with Douglas-Peucker
  (`services/geo.py`) for the zoom. `bounds`/`total` cover every match so the map can frame them.
- Activities without a route are grouped on a `place` (`services/places.py`): `activity.place_id`
  (manual, never touched by syncs) else the place whose `role` is `strength_default` (strength) or
  `other_default` (the rest). Owner's defaults (migration): Jims Gare / Jims Gasperich.
- `/api/activities/{id}` returns aligned series thinned to 1,000 points (speed derived from distance
  when the source has none). Frontend: `MapPage` (`/activites`, `/carte` redirects), `ActivityPage` (`/activites/:id`);
  Leaflet components (`RoutesMap`, `ActivityMap`) are lazy-loaded, use `preferCanvas`, and are
  mocked in unit tests (jsdom has no canvas); E2E stubs the OSM tiles.
- The map opens on the last 14 days (owner's choice). Activities with a start point but no route
  yet (Garmin routes come with the details) are dots at their start, never at a gym.
- Activity tables (`components/ActivityTable.tsx`, week list and map list): flag, town, date, name,
  sport (library pictogram + label, tag in the sport's colour; `SPORT_PICTOS`; walking uses `randonnee`, no `marche` pictogram yet),
  distance (empty for strength / no distance), duration, average and max HR (empty without a reading).
  Rows come from `api/rows.py`. The Course page lists each run with its HR too.
- Town: `activity.location_name` (Garmin `locationName`, Strava `location_city`), else the place's
  `city`. Country: `services/countries.py`, offline point-in-polygon on Natural Earth borders
  (`app/geodata/countries.json.gz`), never a web service. Flags on Windows: bundled font
  (`country-flag-emoji-polyfill`, loaded from the app itself).
- Motorcycle trips (`motorcycling_v2`...) are `transport` with zero training load.

## Mes records (owner's request 2026-12-06)

- `services/records.py` (read-only, nothing stored): per sport a list of metrics, each a list of entries (one value per outing, dated). `rank_entries` gives rank 1-3 (gold, silver, bronze; ties: earliest wins). Metrics: bike = best power 1 s...60 min per ride (`power.activity_efforts`), run = best 1 / 5 / 10 km / half from the streams (treadmill skipped), strength = max load and estimated 1RM per exercise (typed sets), swim = longest session and best pace /100 m (no per-length data), ski = max speed (<= 160 km/h) and longest outing (`SKI_SPORTS` in `classification.py`, names unverified on real data). Hidden and confirmed duplicates never count.
- Routes `GET /api/records` (headline records of each sport, no history) and `GET /api/records/{sport}` (every entry, for the curves). Frontend: `RecordsPage` (`/records`, tab "Mes records" in Entraînement), `RecordsSportPage` (`/records/:sport`), `components/records/` (`EvolutionChart` with medals, `PowerCurveChart`), `utils/records.ts` (units, age of a record, progression).
- Sport pictograms (`SportIcon`, bike / run / strength / swim / ski) and `MedalIcon` live in `components/icons.tsx`: reuse them elsewhere instead of redrawing. Colours: `--sport-ski`, `--medal-gold|silver|bronze` in `theme.css`.

## Race predictor (phase 4)

- `app/services/race/`: pure calculations (`daniels.py` VDOT and paces, `riegel.py`, `plan.py` pace
  plan and feasibility, `efforts.py` form estimate) tested against Daniels' published tables;
  `predictor.py` reads the database. Routes in `api/race.py`, page `RacePage` (`/course`).
- Efforts: runs (`RUN_SPORTS`, not hidden, not duplicate, not treadmill, not `excluded_from_race`)
  of the last 120 days, plus their best 5/10 km from the streams; one effort per run (the best).
  Each gives max(race VDOT, Swain heart-rate VDOT); weight halves every 45 days (owner's choice);
  the estimate is the weighted mean of the better half. Fewer than 3 runs or none in 60 days:
  `insufficient`, and no time is shown.
- `race_target` holds one race at most (owner's: 10 km under 50:00 on 2026-12-13); its target time
  includes hills (0.6 s per metre climbed), so feasibility compares the flat-equivalent time.

## Smoke-free tracking

- `smoking_day` stores only the days WITH a cigarette (count + note); every other day since
  `user_profile.smoke_free_since` (default `DEFAULT_QUIT_DATE` = 2026-09-01 in `services/smoking.py`)
  is smoke-free, today included. Vaping is not tracked. Routes in `api/smoking.py` (every write answers
  with the new counters); card `SmokeFreeSection` on the Santé page. Kept for the future longévité coach.

## AI coaches (phase 5a)

- One model class behind the `LLM` protocol (`app/coach/llm.py`): `OmniRouteLLM`
  (`omniroute.py`, OpenAI-compatible `chat/completions` streamed over httpx, faked with respx).
  Every call goes through OmniRoute (`OMNIROUTE_BASE_URL`, network `llm-net`, référentiel R-05,
  SPT-01); never call a provider directly. Stored messages keep Anthropic's block format;
  `omniroute.py` translates both ways (old Gemini keys in blocks are ignored).
- Package `app/coach/`: `engine.py` (tool loop, max 8 rounds, logs every call), `costs.py`
  (estimated cost in EUR, information only: NO budget in the app, the quota lives in OmniRoute,
  R-07, SPT-02; a refusal raises `LLMError` "◆ Coach dégradé", the rest works), `history.py` (summaries by the light model,
  compaction), `prompts/*.md` (versioned with `<!-- version: ... -->`), `tools/` (typed inputs,
  `extra="forbid"`, results capped at 20,000 chars).
- The model only sees data through tools, never GPS positions; tool results are data, not
  instructions. Memories are proposed by the coach and sent to the model only once accepted.
- Settings: `OMNIROUTE_API_KEY` (from the vault; empty = coach disabled, screen explains it),
  `OMNIROUTE_BASE_URL`, prices per million tokens. OmniRoute refuses a request without a model,
  so the app sends `auto` by default (`COACH_MODEL` / `COACH_LIGHT_MODEL` in the vault override it).
- Routes in the package `api/coach/` (`budget`, `conversations`, `plans`, `memories`); the answer is SSE (`text` / `tool` / `done` / `error`) with its own DB
  session. Tests use `tests/fixtures/fake_llm.py`. Page `CoachPage` (`/coach`), answers rendered by
  `CoachText` (mini-Markdown built from React elements, never raw HTML).

## Longevity coach, weekly plan, evaluation (phase 5b)

- Coach `longevity` (page `/longevite`, prompt `prompts/longevity.md`): its own tools in
  `coach/tools/longevity.py` (daily activity, VO2max, heart-rate zones from each activity's
  AVERAGE HR, smoke-free counters without notes). `COACH_TOOLS` in `coach/tools/__init__.py`
  says which coach gets which tool; only the training coach can propose a plan.
- `propose_weekly_plan` (`coach/tools/plan.py`) stores a `coach_plan` row as `proposed` (week
  from this Monday to two weeks ahead); the engine streams it as an SSE `plan` event, shown by
  `PlanCard`. `PATCH /api/coach/plans/{id}` accepts or rejects; accepting replaces the week's
  previous accepted plan. `GET /api/coach/plans/current` feeds `WeekPlanSection` (page `/plan`)
  and `TodayPlan` (today's sessions on "Ma semaine").
- Evaluation in `backend/evals/` (`make eval`, real paid calls, `--max-eur` cap, synthetic data
  only, reports in `evals/reports/`, gitignored): `scenarios.py` (fixed date 2026-10-18 and
  seed), `checks.py`, `judge.py` (JSON grades 1-5), `report.py`. `--compare file.md` runs a
  prompt variant (coach taken from its version line) next to the current one through
  `Engine.prompt`. `tests/test_evals.py` covers it all with FakeLLM. A new prompt behaviour
  deserves a scenario.

## Longévité tab (owner's request)

- Santé › Bilan longévité (`/sante/longevite`, `LongevitySection`): `services/longevity/` (a package: `model`, `helpers`, `indicators`, `smoke_free`) computes, read-only,
  one indicator per lever (intensity minutes and strength sessions: last 4 COMPLETE weeks; steps,
  sleep, resting HR: last 30 days; VO2max, weight, BMI: latest vs 3 months ago), each with a
  `status` against a public reference (WHO 150 min and 2 strength days, 7-9 h of sleep, 8,000
  steps, BMI 18.5-25; none for VO2max, resting HR, weight) and an `evidence` level. Fewer than 7
  days of data = no value. Strength never counts a typed session twice (`counts_on_its_own`).
- Smoke-free: counters, WHO milestones (frontend `utils/longevity.ts`, a COMPLETE stop; the vape
  keeps nicotine) and resting HR / HRV / sleep / steps in the 30 days before the quit date vs the
  last 30 days (never before the quit date). Shown as a change, not a cause.
- Route `GET /api/longevity`; the longevity coach gets the same data as `get_longevity_overview`
  (prompt `longevity-v2`). French texts only in `utils/longevity.ts`, codes in the API.

## CSV export (owner's request 2026-12-15)

- Réglages › Export (`/export`, `ExportPage`): tick categories, period (all / 12 months / 90 days), "Anonymiser" (default on), then a plain link downloads `GET /api/export/csv` (ZIP, one CSV per category: `;` separator, UTF-8 BOM for Excel, ISO dates). `GET /api/export/categories` lists them.
- `services/export.py` (`CATEGORIES`): columns come from the table itself, so a new column is exported automatically; hide a sensitive one in the category's drop set. Anonymise drops names, free-text notes, GPS, town, places, Strava/Garmin ids, birth date (-> age), injuries, timezone. Dates stay. Never export secrets (credentials, sessions, coach chats). `daily_summary` = one row per day merging sleep, watch day, weight, cigarettes and sport (hidden/duplicates skipped). A new data table deserves a category and a line in `tests/test_export.py`.

## Interface (design pass before phase 6)

- Look (redesign 2026-12-05 "Chrono Éditorial", owner's request): Light (`#f7f6f3` stone, `#ffffff` cards) and Dark (`#0e1014` slate, `#161920` cards) palettes in `styles/theme.css`, with an explicit Light/Dark switcher (`utils/theme.ts`, `components/ThemeToggle.tsx` in sidebar footer and mobile topbar, persisted in `localStorage` as `app_sport_theme` with OS fallback via `prefers-color-scheme: dark`). Surgical QF Crimson accent (`#c81e31` / `#ff5c6c`), frosted-glass mobile bars, 12-col PC Bento grids (`home-bento-top` / `home-bento-bottom`), dark editorial hero card (`TodayPlan`), animated `GoalRing` strokes, bundled `@fontsource-variable/space-grotesk` + `@fontsource-variable/figtree` + `@fontsource-variable/jetbrains-mono`, FRANKS's red QF logo (`src/assets/logo.webp`, 192 px, `QfLogo` on a white tile; PWA icons are the QF ones). Do not set `color-scheme` on `:root` (it broke an e2e click).
  `@quen9669/lignes` stays only for `Picto` and small badges (installed with `frontend/.npmrc` and
  `NPM_TOKEN`: read:packages; PC: `gh auth token`; vault: `apps/app-sport/NPM_TOKEN`); theme.css overrides its tokens with explicit `[data-theme='light']` / `[data-theme='dark']` specificity.
  Sport colours (owner's choice: dark green run, light green walk, brown strength, orange ride, blue swim; `--sport-*`,
  `sportColorVar()`) colour routes, tags and calendar. Map heat uses `--line-ml` (`MAP_COLOR_VAR`). No colour outside the tokens.
  PWA icons in `public/icons/` are drawn from the library's `app-sport` logo (violet on `--bg`).
- Governance (SPT-11, R-23): `components/Governance.tsx` on Sources (freshness of each sync from the journal, ● fine under 6 h,
  ◆ older or last run failed; completeness ✓; colour legend) and `CalcSource` (source + method under TRIMP/ratio on Santé and VDOT on Course).
- Menu in 3 folders (owner's request), all in `src/navigation.ts`: Entraînement (Ma semaine,
  Activités, Muscu, Course, Objectifs), Santé (Résumé, Data (sommeil, récupération, charge, intensité, pas, étages), Poids,
  Tabac, Bilan longévité), Coach (Muscu et cardio, Longévité, Mon plan); Réglages (Profil, Sources, Mes lieux)
  behind the gear. `AppShell` renders both a phone layout (dark top bar with the folder's tabs,
  bottom bar with the folders) and a PC sidebar (>= 60rem); CSS shows one. In unit tests both are in
  the DOM: scope queries by the nav's `aria-label`. E2E opens tabs through `e2e/nav.ts`.
- Each page keeps its own `h1`. A new page needs a route in `App.tsx` and a tab in `navigation.ts`.

## Performance (2026-12-06)

- Every page but `HomePage` is `React.lazy` in `App.tsx` (first load ~97 kB gzip of JS). Fonts: only the latin cut, declared in `styles/fonts.css` (do not import the fontsource packages' own CSS: it adds 4 more cuts to the build). The service worker precaches only `assets/*-latin-wght-*.woff2`, `assets/*.webp` and code, never `exercises/` (144 photos, cached at first view, 1 week).
- Slow API (HAR of 2026-12-06): `/api/records` took 5-8 s on the VPS (decoding every stream, 8 identical calls at once). `services/records.py` now keeps its result in memory under a fingerprint of activities, streams and strength sessions (`sport_records`, one lock), warmed at start-up and after each scheduled sync (`warm_cache`). Any new heavy read-only computation should do the same. `useLoad` keeps the last answer of each load (memory + localStorage, `utils/loadCache.ts`) and shows it at once on the next visit, even after a restart, while refreshing; `App.tsx` also downloads every page's code when idle (`useWarmPages`) (`clearLoadCache()` in tests that render twice with different data; cleared on sign-out).
- The backend gzips text answers (`GZipMiddleware` in `main.py`; SSE is left alone by Starlette). Keep new big images small (webp, displayed size).

## Security and PWA (phase 6a)

- Sign-in: `services/auth.py` (Argon2 `APP_PASSWORD_HASH`, random session token whose SHA-256 is
  stored in `auth_session`, `LoginThrottle`: 5 failures in 15 min lock 15 min, in memory, global).
  Routes in `api/auth.py` (`status`, `login`, `logout`). `require_auth` (`dependencies.py`) guards
  every router in `main.PROTECTED_ROUTERS` and the Strava routes except `/callback`. No password =
  open (development only: `check_production` refuses to start production without one). A new
  router goes into `PROTECTED_ROUTERS` unless it must be reachable signed out.
- Cookie `app_sport_session`: HttpOnly, SameSite=Strict, Secure in production, 30 days
  (`SESSION_DAYS`). Frontend calls use `credentials: 'include'`; a 401 fires
  `AUTH_REQUIRED_EVENT` and `AuthGate` shows `LoginPage`. Tests inject time through `get_now`.
- `security.py` adds the CSP (scripts `'self'` only, images also from tile.openstreetmap.org,
  inline styles allowed for Leaflet/Recharts), nosniff, frame denial, HSTS in production. A new
  external resource needs a CSP change, never a CDN script. `/docs` is off in production.
- `make prod`: `FRONTEND_DIST` makes `frontend.py` serve the build (SPA fallback, `/api/*` stays
  404, no path escape, `index.html`/`sw.js` not cached). No backup of the app's own
  (référentiel R-11, SPT-09): the server's nightly archive copies the `app-sport-data` volume.
- PWA (`vite.config.ts`): `registerType: 'prompt'` (`AppBanners` "Recharger"), app files, logo and
  latin fonts precached, API GETs `NetworkFirst` in `api-cache` (never `/api/auth|coach|strava`).
  Offline: `OfflineBanner` shows the last answer time; non-GET requests fail with
  `OFFLINE_MESSAGE`. "Se déconnecter" (`DeviceSection`, Profil page) empties `api-cache`.
  Install button: `pwa/install.ts` keeps Chrome's `beforeinstallprompt`.
- CI job `security`: pip-audit on the locked export, `npm audit --omit=dev --audit-level=high`,
  gitleaks over the whole history. Dependabot weekly (uv, npm) and monthly (actions).

## Hosting on the owner's PC (phase 6b)

- Owner's choice: the app runs on his Windows PC (WSL2) and is reached through Tailscale only
  (`tailscale serve --bg 8000`, HTTPS on `<machine>.<tailnet>.ts.net`; never `funnel`).
  Guide: `docs/learning/06-telephone-tailscale.md`.
- `make autostart` (`scripts/windows/autostart.sh`) puts an "App Sport" shortcut in the Windows
  Startup folder (no admin rights needed, unlike a log-on scheduled task) that runs, hidden,
  `scripts/windows/start-app.sh` -> `make prod`, log in `backend/data/prod.log`; it refuses
  without `APP_PASSWORD_HASH`. `make autostart-off` removes it, `make prod-restart` restarts the app.
- `FRONTEND_URL` and `STRAVA_REDIRECT_URI` point at the ts.net address; production is same-origin,
  so `CORS_ORIGINS` is not needed there.

## Hosting on the VPS (Coolify, owner's request 2026-11-15)

- The app moves to FRANKS's own VPS (Coolify 4.7.5, also hosts `jobradar` and `supervision`,
  which must NEVER be touched). Own Coolify project `app-sport`, `docker-compose.yml` at the root:
  `sport-app` (`Dockerfile`, non-root, read-only, 512 MB), `sport-tailscale` (userspace Tailscale
  sidecar serving https://app-sport.<tailnet>.ts.net, `deploy/tailscale/serve.json` baked in: no
  bind mounts in Coolify) (no backup container: SPT-09). `sport-app` also joins the external networks `llm-net`
  (OmniRoute) and `obs-net` (supervision probes `http://sport-app:8000/health`).
  NO published port, so the VPS firewall and `docker-private-ports` stay unchanged.
- Data stays SQLite (owner's choice) in the named volume `app-sport-data` (`/data`: database,
  Garmin tokens). Secrets come from the OpenBao vault (`apps/app-sport/<NAME>`), declared in the
  compose as `NAME: ${NAME}`; the vault sync fills Coolify. Guide:
  `docs/learning/07-vps-coolify.md`.

## Monitoring (owner's request 2026-11-15)

- Réglages › Monitoring (`/monitoring`, `MonitoringPage`): `services/monitoring.py` computes, read-only,
  the app's own health from its database and files: last good sync per source (`success` or
  `partial`; warning after 6 h, error after 12 h), failed runs over 7 days, database size, coach (month's estimate; warning if the last call failed), container memory from cgroup v2
  (`/sys/fs/cgroup/memory.current|max`, `unknown` outside Docker). Statuses ok / warning / error /
  unknown; the worst wins, `unknown` never alarms. Technical numbers only, never health data.
  Route `GET /api/monitoring`; French words in `utils/monitoring.ts`.
- Grafana stays the outside watcher (this page is down when the app is): dashboard
  `deploy/grafana/app-sport.json` (uid `app-sport`, folder "App Sport"), cAdvisor + node-exporter
  only, so `supervision` and the JobRadar repo are untouched; imported by hand, see
  `deploy/grafana/README.md`. `GRAFANA_URL` (Coolify variable) shows the "Ouvrir dans Grafana" button.

## Common contract (référentiel R-16, R-26, SPT-06)

- `api/contract.py`, at the root and signed out: `GET /health` (common format, `etat`
  en_service / degrade mapped from the Monitoring statuses; arrete and 503 only when the
  database cannot be read) and
  `GET /vitrine.json` (aggregates only: sessions count, weeks-in-a-row streak). `EXP-04`, line `ml`
  and the step are constants there, kept in step with `expedition.yaml`.
- The app never alerts by itself: `jobs.ping_healthchecks` pings `HEALTHCHECKS_URL` (vault) after
  each scheduled sync, on `/fail` if one could not run.

## Strength templates sent to the watch (owner's request 2026-12-06)

- Muscu page card `StrengthTemplates` ("Mes séances types"): `strength_template` rows (name + JSON list of exercises: sets, reps OR seconds, starting load, rest), five editable starters seeded by the migration (Full body, Haut du corps, Bas du corps, Abdos, Spécial ski). Routes `api/strength_templates.py` (`/api/strength/templates`, CRUD + `POST|DELETE .../garmin`), rules in `services/strength_templates.py` (same as runs: click only, ids kept, no edit/delete while on the watch).
- `services/garmin_strength_workout.py`: `GARMIN_NAMES` maps every catalogue exercise to a Garmin movement (display name of `garminconnect.exercises`; a test fails if a new catalogue exercise is unmapped). Payload built with the library's `create_strength_set` / `create_strength_timed_set` (one load per exercise; FRANKS corrects it on the watch). Rep steps end on the lap button, only the rest is a timer. Templates only accept catalogue exercises. Format unverified on the real Fenix: check after the first send.

- Session guide (owner's request 2026-12-08): the watch cannot show animations for custom workouts (Garmin reserves them to its premade ones), so the "Voir le guide" button of each template (`TemplateGuide`) shows, per exercise in a phone carousel: photos, "À retenir", last loads (+2 kg rule) and three buttons: ✓ À faire (steps with tempo), ✕ À éviter (mistakes with the reason) and ⚖ Poids (`WeightSpark` curve from `/api/strength/progress`). Texts live in `services/exercise_guides.py`, one entry per catalogue exercise (a test fails if one is missing: write its guide when adding an exercise). General technique only, never medical advice; FRANKS proofreads them (CSV recap).

## Indoor bike power (owner's request 2026-12-05)

- Gym ICG bike -> Strava (watts, cadence, no HR); watch -> Garmin (HR). Dedupe hides the Strava twin, but
  `activities_missing_streams` still downloads streams of indoor rides (`_indoor_ride`) even when hidden.
- `services/power.py`: `merged_streams()` lays the twin's watts/cadence on the Garmin timeline (offset = start
  difference), nothing copied in the DB so it fixes itself each sync. `best_efforts()` = best average power for
  1 s ... 60 min with the HR of that effort; `power_records()` = all-time best per duration.
- Shown on the activity page (power chart + "Meilleures puissances"), `GET /api/activities/power-records`, and to
  both coaches (`get_power_records`, `power_efforts` in `get_activity_detail`).

## Runs sent to the Garmin watch (owner's request, running only)

- A `run` session of the weekly plan carries `workout` (`services/workouts.py`, `RunWorkout`:
  optional warm-up, 1-6 blocks of `repeats` × work + optional recovery, optional cool-down; each
  step a duration OR a distance and a pace ZONE). The coach fills zones, never numbers; the app turns
  them into ranges from the current VDOT (`pace_targets`, single Daniels paces widened by ±5 s/km),
  served to the screen as `pace_targets` in `/api/coach/plans/current`.
- `services/garmin_push.py` + routes in `api/plan_workouts.py` (`PUT .../sessions/{i}/workout`,
  `POST|DELETE .../sessions/{i}/garmin`): accepted plans only, future days only, never sent twice,
  no edit while sent. `integrations/health/garmin_workouts.py` is the ONLY Garmin write: create +
  schedule (deleted again if scheduling fails), and remove only the ids stored in
  `session["garmin"]`. Nothing is sent without FRANKS's click (`RunGarminActions`, Mon plan page).

## Ski programme 2027 and plan calendar (owner's request 2026-12-15)

- The programme (64 days, 16 Dec 2026 -> 17 Feb 2027, from FRANKS's HTML dashboard) is ten accepted `coach_plan` weeks, inserted once by the migration `e8a4b6c1d035` from `app/programs/ski_2027.json` (a week that already has an accepted plan is left alone). So the calendar, Accueil, the Garmin push and the coach all use the existing weekly-plan machinery; there is no second plan table.
- A plan session (`PlanSession`) now also has `exercises` (catalogue `TemplateExercise`, strength / mobility only), `travel` (variant without equipment, text) and `done` (ticked off, set by the app, not by the coach); kind `ski` (🎿). 12 exercises were added to the catalogue and to `GARMIN_NAMES` (no demo photo yet: `media=None`; mobility is a new group).
- Watch: runs (steps), strength and mobility (exercises, same payload as the "séances types") go to Garmin from the plan (`garmin_push.py`); ride / walk / ski / rest never do (owner's choice). Never sent without a click.
- `services/plan_sessions.py` + routes in `api/plan_workouts.py`: `PATCH /api/coach/plans/{id}/sessions/{i}` (`day` = move, any week, creates the target week's accepted plan if missing; `done` = tick), `DELETE` same path. A session on the watch is taken off first and sent again at the new date. `GET /api/coach/plans/range?start&end` feeds the calendar, `GET /api/coach/plans/calendar.ics` exports every accepted session (all-day events with emojis, a snapshot: export again after moving sessions; `services/ics.py`).
- Frontend: `PlanCalendar` (month grid) and `SessionDetail` on Mon plan, `TodayPlan` on Accueil shows today's exercises and the next 6 days (emojis in `utils/planKinds.ts`).
- Coach: tool `get_accepted_plan` (training only), prompt `training-v5` (adapt a week for an injury, add upper body once the shoulder is better), `MAX_WEEKS_AHEAD` = 10, eval scenario `ski_plan_knee`. Accepting a new coach plan for a week replaces that week (ticks and watch ids of the old one are lost).

## Plan goals and recalculation (owner's request 2026-12-28)

- Table `plan_goal` (`PlanGoal`: free text, optional date, priority `main` / `secondary`, max 5), replaced as a whole by `GET|PUT /api/plan-goals` (apart from `/api/profile`, so the profile form never erases them). The coach reads them in `get_profile` (`goals`, plus `weeks_to_plan`: up to the week of the LAST dated goal, max this week + 10, else `user_profile.plan_weeks`, default 3, 1-10, `GET|PUT /api/plan-settings`, card `PlanSettingsCard` on Profil).
- Mon plan card `PlanGoalCard`: edit the goals, "Recalculer mon plan" saves them and opens the training coach with a ready question (`setPendingQuestion`). Prompt `training-v7` ("Recalculer le plan"): compare what was done with the plan, serve every goal by priority, one `propose_weekly_plan` per week (its result lists `weeks_proposed_so_far`, so the model can check it covers `weeks_to_plan`). `MAX_ROUNDS` = 16, `MAX_TOKENS` = 8000 (2000 cut the recalculation off before any plan; a cut-off answer now ends with a visible error). The recalculation rewrites weeks of the existing programme (ski included) with the same `PlanSession` shape, so calendar, session detail and Accueil look unchanged.
- Nothing changes until FRANKS accepts: each proposed week is a `PlanCard` with "Accepter", and "Tout accepter (N semaines)" accepts them all (oldest first). A proposed week is compared with the accepted one (`utils/planDiff.ts`: "Nouveau" / "Modifié" badges, "Retiré de ton plan actuel").
- Frozen answers (2026-12-28): one model call also has a wall-clock limit (`CALL_DEADLINE_S` in `omniroute.py`, checked at every line, keep-alives included: httpx's read timeout alone does not catch a gateway that keeps pinging). The engine logs sizes and timings only (`Coach conv=... round=...`, per tool), never content; `ask()` turns any unexpected exception into an SSE `error`, and `askCoach` reports a stream that closes without `done`/`error`.
- Forms fed by `useLoad` are keyed by the loaded values: the kept answer may show first, and a stale form must never be saved over real data.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

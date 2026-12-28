import { API_BASE_URL, ApiError, request, sendJson } from './http'
import type { TemplateExercise } from './strengthTemplates'

export type CoachName = 'training' | 'longevity'

export interface CoachStatus {
  configured: boolean // the app's OmniRoute key is set
  model: string
  // The month's estimated spending, for information: the quota lives in
  // OmniRoute, never in the app (référentiel R-07, SPT-02).
  budget: {
    month: string
    spent_eur: number
  }
}

export interface CoachConversation {
  id: number
  title: string
  created_at: string
  updated_at: string
}

export type PlanSessionKind =
  'run' | 'ride' | 'strength' | 'class' | 'walk' | 'mobility' | 'rest' | 'ski' | 'other'

/** One session of a weekly plan (mirrors PlanSessionOut). */
export interface PlanSession {
  day: string // ISO date
  kind: PlanSessionKind
  title: string
  duration_min: number
  intensity: string
  details: string
  why: string
  workout?: RunWorkout | null // runs: warm-up, blocks, cool-down
  garmin?: GarminSent | null // set once sent to Garmin Connect
  exercises?: TemplateExercise[] // strength / mobility: catalogue exercises
  travel?: string // variant without equipment
  done?: boolean // ticked off by FRANKS
}

/** Pace zones of a workout step; "none" = no pace target (free jog). */
export type PaceKey = 'none' | 'easy' | 'marathon' | 'threshold' | 'interval' | 'repetition'

/** One step: a duration OR a distance (mirrors app/services/workouts.py). */
export interface WorkoutStep {
  duration_s: number | null
  distance_m: number | null
  pace: PaceKey
}

/** `repeats` × (work, then recovery). */
export interface WorkoutBlock {
  repeats: number
  work: WorkoutStep
  recovery: WorkoutStep | null
}

export interface RunWorkout {
  warmup: WorkoutStep | null
  blocks: WorkoutBlock[]
  cooldown: WorkoutStep | null
}

export interface GarminSent {
  workout_id: number
  sent_at: string
}

/** A zone's pace range in seconds per km (slow end first). */
export interface PaceRange {
  slow_s_per_km: number
  fast_s_per_km: number
}

/** A week proposed by the coach (mirrors PlanOut). */
export interface CoachPlan {
  id: number
  coach: CoachName
  week_start: string // Monday
  summary: string
  sessions: PlanSession[]
  status: 'proposed' | 'accepted' | 'rejected' | 'replaced'
}

export interface CurrentPlans {
  this_week: CoachPlan | null
  next_week: CoachPlan | null
  pace_targets: Partial<Record<PaceKey, PaceRange>> // empty while the form is unknown
}

export interface CoachShownMessage {
  role: 'user' | 'assistant'
  text: string
  tools: string[] // French labels of the tools used, e.g. "lit ton sommeil"
  plans: CoachPlan[] // weekly plans proposed in this answer
}

export interface CoachConversationDetail extends CoachConversation {
  messages: CoachShownMessage[]
}

export interface CoachMemory {
  id: number
  text: string
  status: 'proposed' | 'accepted'
}

/** One event of a streamed answer (mirrors app/api/coach.py `_sse`). */
export type CoachEvent =
  | { type: 'text'; text: string }
  | { type: 'tool'; name: string; label: string }
  | ({ type: 'plan' } & CoachPlan)
  | { type: 'done'; cost_eur: number; month_spent_eur: number }
  | { type: 'error'; message: string }

export const fetchCoachStatus = () => request<CoachStatus>('GET', '/api/coach/status')

export const fetchConversations = (coach: CoachName) =>
  request<CoachConversation[]>('GET', `/api/coach/${coach}/conversations`)

export const createConversation = (coach: CoachName) =>
  request<CoachConversationDetail>('POST', `/api/coach/${coach}/conversations`)

export const fetchConversation = (id: number) =>
  request<CoachConversationDetail>('GET', `/api/coach/conversations/${id}`)

export const deleteConversation = (id: number) =>
  request<void>('DELETE', `/api/coach/conversations/${id}`)

export const fetchMemories = (coach: CoachName) =>
  request<CoachMemory[]>('GET', `/api/coach/${coach}/memories`)

export const addMemory = (coach: CoachName, text: string) =>
  sendJson<CoachMemory>('POST', `/api/coach/${coach}/memories`, { text })

export const updateMemory = (id: number, change: { text?: string; accepted?: boolean }) =>
  sendJson<CoachMemory>('PATCH', `/api/coach/memories/${id}`, change)

export const deleteMemory = (id: number) => request<void>('DELETE', `/api/coach/memories/${id}`)

export const fetchCurrentPlans = () => request<CurrentPlans>('GET', '/api/coach/plans/current')

export const decidePlan = (id: number, accepted: boolean) =>
  sendJson<CoachPlan>('PATCH', `/api/coach/plans/${id}`, { accepted })

// The runs of an accepted plan: edit their steps, send them to Garmin, take them back.
const sessionPath = (planId: number, index: number) =>
  `/api/coach/plans/${planId}/sessions/${index}`

export const updateSessionWorkout = (planId: number, index: number, workout: RunWorkout) =>
  sendJson<CoachPlan>('PUT', `${sessionPath(planId, index)}/workout`, workout)

export const sendSessionToGarmin = (planId: number, index: number) =>
  request<CoachPlan>('POST', `${sessionPath(planId, index)}/garmin`)

export const removeSessionFromGarmin = (planId: number, index: number) =>
  request<CoachPlan>('DELETE', `${sessionPath(planId, index)}/garmin`)

// Calendar: every accepted plan touching a period, and what FRANKS does with one session.
export interface PlansRange {
  plans: CoachPlan[]
  pace_targets: CurrentPlans['pace_targets']
}

export const fetchPlansRange = (start: string, end: string) =>
  request<PlansRange>('GET', `/api/coach/plans/range?start=${start}&end=${end}`)

/** Move a session to another day (any week) and/or tick it off. */
export const changeSession = (
  planId: number,
  index: number,
  change: { day?: string; done?: boolean },
) => sendJson<CoachPlan>('PATCH', sessionPath(planId, index), change)

export const deleteSession = (planId: number, index: number) =>
  request<CoachPlan>('DELETE', sessionPath(planId, index))

/**
 * Ask the coach and receive its answer piece by piece.
 *
 * The backend answers with Server-Sent Events: blocks separated by a blank
 * line, each with an `event:` line and a JSON `data:` line. EventSource only
 * does GET requests, so the stream is read by hand with fetch.
 */
export async function askCoach(
  conversationId: number,
  text: string,
  onEvent: (event: CoachEvent) => void,
): Promise<void> {
  const response = await fetch(
    `${API_BASE_URL}/api/coach/conversations/${conversationId}/messages`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
      credentials: 'include',
    },
  )
  if (!response.ok || !response.body) {
    throw new ApiError(response.status, `Le coach ne répond pas (${response.status}).`)
  }
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  let buffer = ''
  let ended = false // a 'done' or 'error' event arrived: the answer really finished
  for (;;) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += value
    // Handle every complete block; keep an unfinished one for the next chunk.
    let end = buffer.indexOf('\n\n')
    while (end !== -1) {
      const event = parseSseBlock(buffer.slice(0, end))
      if (event) {
        if (event.type === 'done' || event.type === 'error') ended = true
        onEvent(event)
      }
      buffer = buffer.slice(end + 2)
      end = buffer.indexOf('\n\n')
    }
  }
  // The server closed the stream without saying it was over (restart, proxy cut):
  // tell FRANKS instead of leaving a half answer that looks finished.
  if (!ended) {
    onEvent({ type: 'error', message: 'La réponse du coach s’est interrompue, réessaie.' })
  }
}

function parseSseBlock(block: string): CoachEvent | null {
  let name = ''
  let data = ''
  for (const line of block.split('\n')) {
    if (line.startsWith('event: ')) name = line.slice(7)
    else if (line.startsWith('data: ')) data += line.slice(6)
  }
  if (!name || !data) return null
  return { type: name, ...(JSON.parse(data) as object) } as CoachEvent
}

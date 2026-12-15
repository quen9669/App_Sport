// One emoji and one French label per kind of planned session (plan card, calendar, home).
import type { PlanSessionKind } from '../api/coach'

export const KINDS: Record<PlanSessionKind, { emoji: string; label: string }> = {
  run: { emoji: '🏃', label: 'Course' },
  ride: { emoji: '🚴', label: 'Vélo' },
  strength: { emoji: '🏋️', label: 'Muscu' },
  class: { emoji: '🤸', label: 'Cours collectif' },
  walk: { emoji: '🚶', label: 'Marche' },
  mobility: { emoji: '🧘', label: 'Mobilité' },
  rest: { emoji: '😴', label: 'Repos' },
  ski: { emoji: '🎿', label: 'Ski' },
  other: { emoji: '✳️', label: 'Autre' },
}

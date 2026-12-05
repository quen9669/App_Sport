import type { Exercise } from '../api/strength'

/** Group by category (the backend's category order), names sorted A to Z in French. */
export function groupAlphabetically(exercises: Exercise[]): [string, Exercise[]][] {
  const groups = new Map<string, Exercise[]>()
  for (const exercise of exercises) {
    groups.set(exercise.group, [...(groups.get(exercise.group) ?? []), exercise])
  }
  return [...groups].map(([group, items]) => [
    group,
    [...items].sort((a, b) => a.name.localeCompare(b.name, 'fr')),
  ])
}

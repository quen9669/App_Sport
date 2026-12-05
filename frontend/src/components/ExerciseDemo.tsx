// Small "animation" under the exercise list: the two photos of the movement
// (start and end position) fade in and out, so a beginner can check it is the
// right machine or movement. Photos: free-exercise-db (public domain).
import type { Exercise } from '../api/strength'

export default function ExerciseDemo({ exercise }: { exercise: Exercise | undefined }) {
  if (!exercise?.media) return null
  const base = `/exercises/${encodeURIComponent(exercise.media)}`
  return (
    <figure className="exercise-demo">
      {/* Decorative: the tip below says the same thing in words. */}
      <div className="exercise-demo__frames" aria-hidden="true">
        <img src={`${base}/0.webp`} alt="" width="180" height="180" />
        <img src={`${base}/1.webp`} alt="" width="180" height="180" />
      </div>
      {exercise.tip && <figcaption>{exercise.tip}</figcaption>}
    </figure>
  )
}

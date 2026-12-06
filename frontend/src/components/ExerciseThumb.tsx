// Small photo of an exercise (first frame), shown next to its name so FRANKS can
// check it is the right movement. Nothing is drawn for a free-typed exercise.
import type { Exercise } from '../api/strength'

export default function ExerciseThumb({
  exercises,
  name,
}: {
  exercises: Exercise[]
  name: string
}) {
  const media = exercises.find((exercise) => exercise.name === name)?.media
  if (!media) return null
  return (
    <img
      className="exercise-thumb"
      src={`/exercises/${encodeURIComponent(media)}/0.webp`}
      alt=""
      width="40"
      height="40"
      loading="lazy"
    />
  )
}

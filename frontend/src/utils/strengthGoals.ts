// Goals offered on the Muscu page, and the question sent to the coach.
// The coach reads the history, the loads and the exercise library by itself
// (its tools), so the question only says WHAT FRANKS wants.
export const STRENGTH_GOALS: { label: string; wish: string }[] = [
  { label: 'Bras, épaules, dos', wish: 'une séance bras, épaules et dos' },
  { label: 'Full body', wish: 'une séance complète du corps (full body)' },
  { label: 'Jambes', wish: 'une séance jambes' },
  {
    label: 'Ski hors-piste (février)',
    wish: 'une séance pour arriver le plus musclé possible à mon séjour de ski hors-piste en février (jambes, fessiers, gainage, endurance de force)',
  },
  {
    label: 'Trail 40 km',
    wish: 'une séance de salle qui m’aide pour un trail de 40 km (jambes, mollets, gainage, montées)',
  },
  {
    label: 'Épaule (façon kiné)',
    wish: 'une séance de renforcement de l’épaule façon kinésithérapie, car j’ai de petits soucis d’épaule',
  },
]

export const goalQuestion = (wish: string): string =>
  `Propose-moi ma prochaine séance de musculation : ${wish}. ` +
  'Appuie-toi sur mon historique et mes charges, et utilise les exercices de la bibliothèque de l’app.'

// Handed to the coach page when it opens (a module variable: no router needed).
let pending: string | null = null
export const setPendingQuestion = (question: string): void => {
  pending = question
}
export const takePendingQuestion = (): string | null => {
  const question = pending
  pending = null
  return question
}

// French names of the muscle codes sent by the API (the codes are the ones of
// the body-map drawing). Only the screen speaks French; the API sends codes.
export const MUSCLE_LABELS: Record<string, string> = {
  trapezius: 'Trapèzes',
  'upper-back': 'Haut du dos',
  'lower-back': 'Lombaires',
  chest: 'Pectoraux',
  biceps: 'Biceps',
  triceps: 'Triceps',
  forearm: 'Avant-bras',
  'back-deltoids': 'Arrière d’épaule',
  'front-deltoids': 'Avant d’épaule',
  abs: 'Abdos',
  obliques: 'Obliques',
  adductor: 'Adducteurs',
  abductors: 'Abducteurs',
  hamstring: 'Ischio-jambiers',
  quadriceps: 'Quadriceps',
  calves: 'Mollets',
  gluteal: 'Fessiers',
  neck: 'Cou',
}

export const muscleNames = (codes: string[]): string =>
  codes.map((code) => MUSCLE_LABELS[code] ?? code).join(', ')

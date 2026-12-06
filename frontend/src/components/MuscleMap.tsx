// Front and back body drawings with the muscles of a session coloured:
// strong colour = main muscles, light colour = helping muscles.
// Colours come from the theme tokens (read once here: the drawing library
// wants colour values, not CSS variables).
import Model, { type Muscle } from 'react-body-highlighter'

import { useTheme } from '../utils/theme'

interface Props {
  primary: string[]
  secondary: string[]
}

function tokenColor(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim()
}

export default function MuscleMap({ primary, secondary }: Props) {
  // Re-read CSS tokens when the user flips between Light and Dark themes.
  useTheme()
  // The library colours a muscle by how many exercises list it: main muscles
  // are listed twice (strong colour), helping ones once (light colour).
  const data = [
    { name: 'principaux', muscles: primary as Muscle[] },
    { name: 'principaux (bis)', muscles: primary as Muscle[] },
    { name: 'secondaires', muscles: secondary as Muscle[] },
  ]
  const colors = [tokenColor('--muscle-secondary'), tokenColor('--accent-2')]
  const common = { data, highlightedColors: colors, bodyColor: tokenColor('--border') }
  return (
    <figure className="muscle-map">
      <div
        className="muscle-map__bodies"
        role="img"
        aria-label="Muscles travaillés, vue de face et de dos"
      >
        <Model {...common} type="anterior" style={{ width: '9rem' }} />
        <Model {...common} type="posterior" style={{ width: '9rem' }} />
      </div>
      <figcaption className="hint">
        <span className="muscle-map__dot muscle-map__dot--main" /> Muscles principaux{' '}
        <span className="muscle-map__dot muscle-map__dot--help" /> Muscles secondaires
      </figcaption>
    </figure>
  )
}

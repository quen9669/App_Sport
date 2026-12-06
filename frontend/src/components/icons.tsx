// Line icons drawn inline (no icon font, no CDN). They take the text colour
// (currentColor), so the active folder turns red with its label.
import type { ReactNode } from 'react'

import type { FolderId } from '../navigation'

const common = {
  width: 24,
  height: 24,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
}

export function FolderIcon({ id }: { id: FolderId }) {
  switch (id) {
    case 'training': // a runner
      return (
        <svg {...common}>
          <circle cx="14" cy="4" r="2" />
          <path d="M7 22l3-6 3 2v4M10 16l2-6 4 3h3M12 10l-4 1-2 3" />
        </svg>
      )
    case 'health': // a heart
      return (
        <svg {...common}>
          <path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z" />
        </svg>
      )
    case 'coach': // a speech bubble
      return (
        <svg {...common}>
          <path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z" />
        </svg>
      )
    case 'settings':
      return <GearIcon />
  }
}

export function GearIcon() {
  // A cog (Feather's "settings" shape), so it never reads as a sun.
  return (
    <svg {...common}>
      <circle cx="12" cy="12" r="3" />
      <path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z" />
    </svg>
  )
}

// --- Sport pictograms and medals (one place, reused by every screen) ---------------
// Same line style as the folder icons above; they take the text colour, so a
// card sets `color: var(--sport-ride)` and the icon follows.
export type SportIconName = 'ride' | 'run' | 'strength' | 'swim' | 'ski'

const SPORT_PATHS: Record<SportIconName, ReactNode> = {
  ride: (
    <>
      <circle cx="6" cy="17" r="3.8" />
      <circle cx="18" cy="17" r="3.8" />
      <path d="M6 17l4-8h6l2 8M10 9l3 8M9 6h3" />
    </>
  ),
  run: (
    <>
      <circle cx="14" cy="4" r="2" />
      <path d="M7 22l3-6 3 2v4M10 16l2-6 4 3h3M12 10l-4 1-2 3" />
    </>
  ),
  strength: <path d="M2 12h20M5 7v10M8.5 9v6M15.5 9v6M19 7v10" />,
  swim: (
    <>
      <circle cx="16" cy="6" r="2" />
      <path d="M4 12l5-3 4 2M2 17c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 6 0M2 21c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 6 0" />
    </>
  ),
  ski: (
    <>
      <circle cx="15" cy="4" r="2" />
      <path d="M13 8l-2 5 4 2 1 5M11 13l-5 1M13 8l5 2M3 21l18-6" />
    </>
  ),
}

export function SportIcon({ sport, size = 22 }: { sport: SportIconName; size?: number }) {
  return (
    <svg {...common} width={size} height={size}>
      {SPORT_PATHS[sport]}
    </svg>
  )
}

/** A gold, silver or bronze medal (colours: --medal-gold / -silver / -bronze). */
export function MedalIcon({ rank, size = 18 }: { rank: 1 | 2 | 3; size?: number }) {
  const name = { 1: 'gold', 2: 'silver', 3: 'bronze' }[rank]
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      aria-hidden="true"
      style={{ color: `var(--medal-${name})` }}
    >
      <path d="M7 2h3.5l1.5 5-2 1zM17 2h-3.5L12 7l2 1z" fill="currentColor" opacity="0.45" />
      <circle cx="12" cy="15" r="7" fill="currentColor" />
      <circle cx="12" cy="15" r="4.6" fill="none" stroke="#fff" strokeWidth="1.2" opacity="0.65" />
      <text x="12" y="18.2" textAnchor="middle" fontSize="8.5" fontWeight="700" fill="#fff">
        {rank}
      </text>
    </svg>
  )
}

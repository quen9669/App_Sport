// Shared chart styling and animation guard (instant in Vitest, smooth in browsers).
import type { CSSProperties } from 'react'

export const CHART_ANIMATED = !import.meta.env.VITEST
export const CHART_ANIMATION_MS = 450

export const CHART_TOOLTIP_STYLE: CSSProperties = {
  background: 'var(--surface)',
  border: '1px solid var(--border)',
  borderRadius: '10px',
  boxShadow: 'var(--shadow-md)',
  color: 'var(--text)',
  fontSize: '0.85rem',
  fontVariantNumeric: 'tabular-nums',
}

// Light / Dark theme preference manager: persists the user's explicit choice in
// localStorage, falls back to the OS preference when unset, and applies it via
// `data-theme` on <html>. Never sets CSS `color-scheme` on `:root` (known to
// interfere with an E2E click).
import { useEffect, useState } from 'react'

export type Theme = 'light' | 'dark'

const STORAGE_KEY = 'app_sport_theme'
const THEME_EVENT = 'app-sport:theme-change'

// Kept in sync with theme.css --bg tokens so the Android PWA status bar matches.
const THEME_COLORS: Record<Theme, string> = {
  light: '#f7f6f3',
  dark: '#0e1014',
}

/** Reads the user's stored theme preference, or null if none is saved. */
export function getStoredTheme(): Theme | null {
  try {
    const value = window.localStorage.getItem(STORAGE_KEY)
    return value === 'light' || value === 'dark' ? value : null
  } catch {
    return null
  }
}

/** Reads the OS/browser colour-scheme preference (defaults to light in tests). */
export function getSystemTheme(): Theme {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return 'light'
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

/** Active theme: explicit user choice first, otherwise the OS preference. */
export function getActiveTheme(): Theme {
  return getStoredTheme() ?? getSystemTheme()
}

/** Updates <html data-theme>, <meta name="theme-color">, and notifies listeners. */
export function applyTheme(theme: Theme): void {
  if (typeof document === 'undefined') return
  document.documentElement.dataset.theme = theme
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) meta.setAttribute('content', THEME_COLORS[theme])
  if (typeof window !== 'undefined') {
    window.dispatchEvent(new CustomEvent<Theme>(THEME_EVENT, { detail: theme }))
  }
}

/** Persists a theme choice and applies it immediately. */
export function setTheme(theme: Theme): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, theme)
  } catch {
    // Ignore storage errors (private browsing / quota): still apply for this session.
  }
  applyTheme(theme)
}

/** Flips between light and dark themes and saves the new choice. */
export function toggleTheme(): Theme {
  const next: Theme = getActiveTheme() === 'dark' ? 'light' : 'dark'
  setTheme(next)
  return next
}

/** Applies the initial theme at boot and tracks OS changes until overridden. */
export function initTheme(): () => void {
  applyTheme(getActiveTheme())
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
    return () => {}
  }
  const media = window.matchMedia('(prefers-color-scheme: dark)')
  const onChange = (event: MediaQueryListEvent) => {
    // Respect an explicit choice once FRANKS has picked one in the UI.
    if (getStoredTheme() === null) {
      applyTheme(event.matches ? 'dark' : 'light')
    }
  }
  media.addEventListener('change', onChange)
  return () => media.removeEventListener('change', onChange)
}

/** React hook keeping components (and canvas/SVG charts) synced to theme changes. */
export function useTheme(): {
  theme: Theme
  setTheme: (theme: Theme) => void
  toggleTheme: () => Theme
} {
  const [theme, setCurrent] = useState<Theme>(getActiveTheme)

  useEffect(() => {
    const sync = () => setCurrent(getActiveTheme())
    window.addEventListener(THEME_EVENT, sync)
    return () => window.removeEventListener(THEME_EVENT, sync)
  }, [])

  return { theme, setTheme, toggleTheme }
}

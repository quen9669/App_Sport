// Unit tests for the Light / Dark theme preference manager.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { applyTheme, getActiveTheme, initTheme, setTheme, toggleTheme } from './theme'

describe('theme', () => {
  beforeEach(() => {
    window.localStorage.clear()
    delete document.documentElement.dataset.theme
    document.head.innerHTML = '<meta name="theme-color" content="#f7f6f3" />'
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('defaults to light when no preference or dark OS match is set', () => {
    expect(getActiveTheme()).toBe('light')
    initTheme()
    expect(document.documentElement.dataset.theme).toBe('light')
  })

  it('follows prefers-color-scheme: dark until an explicit choice is saved', () => {
    vi.stubGlobal(
      'matchMedia',
      vi.fn().mockReturnValue({
        matches: true,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      }),
    )

    expect(getActiveTheme()).toBe('dark')
    initTheme()
    expect(document.documentElement.dataset.theme).toBe('dark')
    expect(document.querySelector('meta[name="theme-color"]')).toHaveAttribute('content', '#0e1014')
  })

  it('persists explicit theme selection and updates <html data-theme> and theme-color', () => {
    setTheme('dark')
    expect(window.localStorage.getItem('app_sport_theme')).toBe('dark')
    expect(document.documentElement.dataset.theme).toBe('dark')
    expect(document.querySelector('meta[name="theme-color"]')).toHaveAttribute('content', '#0e1014')

    const next = toggleTheme()
    expect(next).toBe('light')
    expect(window.localStorage.getItem('app_sport_theme')).toBe('light')
    expect(document.documentElement.dataset.theme).toBe('light')
    expect(document.querySelector('meta[name="theme-color"]')).toHaveAttribute('content', '#f7f6f3')
  })

  it('dispatches a theme-change event on applyTheme', () => {
    const listener = vi.fn()
    window.addEventListener('app-sport:theme-change', listener)
    applyTheme('dark')
    expect(listener).toHaveBeenCalledTimes(1)
    window.removeEventListener('app-sport:theme-change', listener)
  })
})

// Unit tests for <ThemeToggle />: flips between light and dark and keeps aria-label clear.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it } from 'vitest'

import { setTheme } from '../utils/theme'
import ThemeToggle from './ThemeToggle'

describe('ThemeToggle', () => {
  beforeEach(() => {
    window.localStorage.clear()
    setTheme('light')
  })

  it('toggles from light to dark and back with accessible labels', async () => {
    render(<ThemeToggle />)

    const button = screen.getByRole('button', { name: 'Passer en mode sombre' })
    expect(button).toHaveTextContent('Mode sombre')

    await userEvent.click(button)

    expect(document.documentElement.dataset.theme).toBe('dark')
    const back = screen.getByRole('button', { name: 'Passer en mode clair' })
    expect(back).toHaveTextContent('Mode clair')

    await userEvent.click(back)

    expect(document.documentElement.dataset.theme).toBe('light')
  })

  it('renders icon-only compact mode without visible text', () => {
    render(<ThemeToggle compact />)

    const button = screen.getByRole('button', { name: 'Passer en mode sombre' })
    expect(button).toHaveClass('theme-toggle--compact')
    expect(button.textContent).toBe('')
  })
})

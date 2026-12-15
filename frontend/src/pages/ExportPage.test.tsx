// Unit tests for the Export page (Réglages), with a fake backend.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { clearLoadCache } from '../hooks/useLoad'
import { fakeBackend } from '../test/fakeBackend'
import ExportPage from './ExportPage'

const CATEGORIES = [
  { key: 'activities', label: 'Activités', group: 'training', default: true },
  { key: 'streams', label: 'Courbes détaillées', group: 'training', default: false },
  { key: 'sleep', label: 'Sommeil', group: 'health', default: true },
]

afterEach(() => {
  vi.unstubAllGlobals()
  clearLoadCache()
})

describe('ExportPage', () => {
  it('pre-selects the suggested categories and builds the download link', async () => {
    fakeBackend({ 'GET /api/export/categories': CATEGORIES })
    render(<ExportPage />)
    const link = await screen.findByRole('link', { name: /Télécharger l’export \(2 fichiers\)/ })
    const url = new URL(link.getAttribute('href') ?? '')
    expect(url.searchParams.getAll('categories')).toEqual(['activities', 'sleep'])
    expect(url.searchParams.get('anonymise')).toBe('true')
    expect(url.searchParams.get('since')).toBeNull()
  })

  it('follows the choices: category, anonymise, period', async () => {
    fakeBackend({ 'GET /api/export/categories': CATEGORIES })
    render(<ExportPage />)
    await screen.findByRole('link', { name: /Télécharger/ })
    await userEvent.click(screen.getByLabelText('Courbes détaillées'))
    await userEvent.click(screen.getByLabelText('Anonymiser'))
    await userEvent.click(screen.getByRole('button', { name: '90 jours' }))
    const url = new URL(
      screen.getByRole('link', { name: /Télécharger/ }).getAttribute('href') ?? '',
    )
    expect(url.searchParams.getAll('categories')).toEqual(['activities', 'streams', 'sleep'])
    expect(url.searchParams.get('anonymise')).toBe('false')
    expect(url.searchParams.get('since')).toMatch(/^\d{4}-\d{2}-\d{2}$/)
  })

  it('offers no download when nothing is ticked', async () => {
    fakeBackend({ 'GET /api/export/categories': CATEGORIES })
    render(<ExportPage />)
    await screen.findByRole('link', { name: /Télécharger/ })
    await userEvent.click(screen.getByLabelText('Activités'))
    await userEvent.click(screen.getByLabelText('Sommeil'))
    expect(screen.queryByRole('link', { name: /Télécharger/ })).toBeNull()
    expect(screen.getByText('Coche au moins une catégorie.')).toBeTruthy()
  })
})

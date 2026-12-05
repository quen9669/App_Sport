import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { describe, expect, it } from 'vitest'

import { takePendingQuestion } from '../utils/strengthGoals'
import NextSessionCard from './NextSessionCard'

describe('NextSessionCard', () => {
  it('hands the chosen goal to the coach page and opens it', async () => {
    render(
      <MemoryRouter initialEntries={['/muscu']}>
        <Routes>
          <Route path="/muscu" element={<NextSessionCard />} />
          <Route path="/coach" element={<p>page du coach</p>} />
        </Routes>
      </MemoryRouter>,
    )

    await userEvent.click(screen.getByRole('button', { name: 'Trail 40 km' }))

    expect(await screen.findByText('page du coach')).toBeInTheDocument()
    expect(takePendingQuestion()).toMatch(/trail de 40 km/)
    expect(takePendingQuestion()).toBeNull() // taken once
  })
})

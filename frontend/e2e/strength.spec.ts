// Gym flow: log two sets of squats (the second with "Répéter la série"), save the
// session, and find it in the recent sessions and on the home page.
import { expect, test } from '@playwright/test'

import { openTab } from './nav'

test('log a strength session at the gym', async ({ page }) => {
  await page.goto('/muscu')
  await page.getByRole('button', { name: 'Squat', exact: true }).click()
  // Seed data already has squats: the last load is proposed.
  await expect(page.getByLabel('Charge (kg)')).not.toHaveValue('')

  await page.getByRole('button', { name: 'Ajouter la série' }).click()
  await page.getByRole('button', { name: 'Répéter la série' }).click()
  await expect(page.getByRole('heading', { name: '2 séries' })).toBeVisible()

  // The draft survives a reload (phone locked, app closed...).
  await page.reload()
  await expect(page.getByRole('heading', { name: '2 séries' })).toBeVisible()

  await page.getByLabel('Durée (min)').fill('45')
  await page.getByRole('button', { name: 'Terminer la séance' }).click()
  await expect(page.getByText('Séance enregistrée. Bravo !')).toBeVisible()
  // In "Dernières séances": the summary line is visible, the sets are folded inside.
  await expect(page.getByText(/^2 séries · Squat$/).first()).toBeVisible()

  await openTab(page, 'Entraînement', 'Ma semaine')
  await expect(page.getByRole('heading', { name: 'Musculation saisie' })).toBeVisible()
})

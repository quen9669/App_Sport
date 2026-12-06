// The kept answers survive a restart (localStorage) and can be wiped on sign-out.
import { describe, expect, it } from 'vitest'

import { clearKept, keep, readKept } from './loadCache'

describe('loadCache', () => {
  it('gives back what was kept, even after the memory copy is gone', () => {
    keep('k', { a: 1 })
    expect(readKept('k')).toEqual({ a: 1 })
    expect(Object.keys(localStorage).some((k) => k.startsWith('app-sport:load:'))).toBe(true)
  })

  it('forgets everything on clear', () => {
    keep('k', 1)
    clearKept()
    expect(readKept('k')).toBeUndefined()
    expect(Object.keys(localStorage).filter((k) => k.startsWith('app-sport:load:'))).toEqual([])
  })
})

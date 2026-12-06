// Loads data from the backend once (and again when `deps` change or `reload()` is called).
// One place for the "fetch, ignore the answer if the page left, keep the error" pattern.
import { useCallback, useEffect, useMemo, useState, type DependencyList } from 'react'

import { probeRequests } from '../api/http'

import { clearKept, keep, readKept } from '../utils/loadCache'

// The last answer of each load is kept (memory + this device, see loadCache.ts). Opening a
// page shows it at once while a fresh copy is fetched behind it: the screen never waits
// for the server. The key is the addresses the loader reads (probeRequests).

/** Forget every kept answer (sign-out, tests). */
export const clearLoadCache = clearKept

export function useLoad<T>(fetcher: () => Promise<T>, deps: DependencyList = []) {
  // The kept answer's name: the addresses this loader reads (empty = nothing is kept).
  const depsKey = JSON.stringify(deps)
  // eslint-disable-next-line react-hooks/exhaustive-deps -- `deps` says when the loader changes
  const key = useMemo(() => probeRequests(fetcher).join(' '), [depsKey])
  const [data, setData] = useState<T | null>(() => (key ? readKept<T>(key) : undefined) ?? null)
  const [error, setError] = useState<unknown>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let cancelled = false // the answer of a page that has already gone is ignored
    fetcher()
      .then((result) => {
        if (key) keep(key, result)
        if (cancelled) return
        setData(result)
        setError(null)
      })
      .catch((err: unknown) => {
        if (!cancelled) setError(err)
      })
    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps -- `fetcher` is a new function each render; `deps` says when to reload
  }, [...deps, tick])

  const reload = useCallback(() => setTick((value) => value + 1), [])
  // For screens whose actions answer with fresh data: use it, and forget an old load error.
  const replace = useCallback(
    (value: T) => {
      if (key) keep(key, value)
      setData(value)
      setError(null)
    },
    [key],
  )
  return { data, error, reload, replace, setData }
}

/** Like `useLoad`, but only calls the backend while `needed` is true (e.g. a tab that shows the data). */
export function useLoadWhen<T>(
  needed: boolean,
  fetcher: () => Promise<T>,
  deps: DependencyList = [],
) {
  return useLoad<T | null>(() => (needed ? fetcher() : Promise.resolve(null)), [needed, ...deps])
}

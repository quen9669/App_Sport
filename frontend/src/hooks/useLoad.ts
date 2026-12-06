// Loads data from the backend once (and again when `deps` change or `reload()` is called).
// One place for the "fetch, ignore the answer if the page left, keep the error" pattern.
import { useCallback, useEffect, useState, type DependencyList } from 'react'

// The last answer of each load, kept in memory while the app stays open. Opening a page
// again shows it at once (0 ms) while a fresh copy is fetched behind it: the screen no
// longer waits for the server each time. The key is the fetcher's text plus its deps.
const lastAnswers = new Map<string, unknown>()

/** Forget every kept answer (sign-out, tests). */
export function clearLoadCache() {
  lastAnswers.clear()
}

export function useLoad<T>(fetcher: () => Promise<T>, deps: DependencyList = []) {
  const key = fetcher.toString() + JSON.stringify(deps)
  const [data, setData] = useState<T | null>(() => (lastAnswers.get(key) as T | undefined) ?? null)
  const [error, setError] = useState<unknown>(null)
  const [tick, setTick] = useState(0)

  useEffect(() => {
    let cancelled = false // the answer of a page that has already gone is ignored
    fetcher()
      .then((result) => {
        lastAnswers.set(key, result)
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
      lastAnswers.set(key, value)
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

// The last answer of each screen's data, kept in memory AND on this device (localStorage),
// so a page opens at once even right after the app was closed and reopened; the fresh
// answer replaces it a moment later (see useLoad). Emptied on sign-out (clearLoadCache).
const PREFIX = 'app-sport:load:'
const MAX_ENTRIES = 120 // old app versions leave keys behind: past this, start again
const memory = new Map<string, unknown>()

// A short stable name for a long key (the key is the fetcher's source text).
function storageKey(key: string): string {
  let hash = 5381
  for (let i = 0; i < key.length; i += 1) hash = ((hash << 5) + hash + key.charCodeAt(i)) | 0
  return PREFIX + (hash >>> 0).toString(36) + key.length.toString(36)
}

export function readKept<T>(key: string): T | undefined {
  if (memory.has(key)) return memory.get(key) as T
  try {
    const raw = localStorage.getItem(storageKey(key))
    if (raw === null) return undefined
    const value = JSON.parse(raw) as T
    memory.set(key, value)
    return value
  } catch {
    return undefined // storage unavailable or damaged entry: just load normally
  }
}

export function keep(key: string, value: unknown) {
  memory.set(key, value)
  try {
    const keys = Object.keys(localStorage).filter((k) => k.startsWith(PREFIX))
    if (keys.length > MAX_ENTRIES) keys.forEach((k) => localStorage.removeItem(k))
    localStorage.setItem(storageKey(key), JSON.stringify(value))
  } catch {
    // Full or unavailable: the in-memory copy still works.
  }
}

export function clearKept() {
  memory.clear()
  try {
    Object.keys(localStorage)
      .filter((k) => k.startsWith(PREFIX))
      .forEach((k) => localStorage.removeItem(k))
  } catch {
    // Nothing was kept there.
  }
}

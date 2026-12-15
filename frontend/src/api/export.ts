import { API_BASE_URL, request } from './http'

/** One kind of data that can go into the export (mirrors the backend's CategoryOut). */
export interface ExportCategory {
  key: string
  label: string
  group: 'training' | 'health' | 'other'
  default: boolean
}

export const fetchExportCategories = () =>
  request<ExportCategory[]>('GET', '/api/export/categories')

/**
 * Address of the ZIP. A plain link is enough: the browser downloads the file and
 * sends the session cookie itself, so no JavaScript has to hold the data.
 */
export function exportCsvUrl(keys: string[], anonymise: boolean, since: string | null): string {
  const params = new URLSearchParams()
  keys.forEach((key) => params.append('categories', key))
  params.set('anonymise', String(anonymise))
  if (since) params.set('since', since)
  return `${API_BASE_URL}/api/export/csv?${params.toString()}`
}

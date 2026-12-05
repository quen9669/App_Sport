import type { Category } from './goals'
import { queryString, request, sendJson } from './http'

export type SportGroup = 'run' | 'ride' | 'walk' | 'swim' | 'strength' | 'other'

/** The columns of an activity table (mirrors ActivityRowFields). */
export interface ActivityRow {
  id: number
  name: string
  sport: SportGroup
  start_time: string
  distance_m: number | null
  moving_time_s: number | null
  elapsed_time_s: number
  city: string | null
  country_code: string | null // "LU", shown as a flag
  average_heartrate: number | null // bpm, from the watch
  max_heartrate: number | null
}

/** One route on the map (mirrors MapRouteOut). */
export interface MapRoute extends ActivityRow {
  sport_type: string
  elevation_gain_m: number | null
  average_speed_mps: number | null
  polyline: string // encoded, simplified for the zoom level
}

export interface MapPlace {
  id: number
  name: string
  latitude: number
  longitude: number
  activity_count: number
  activities: ActivityRow[] // the most recent ones, newest first
}

/** An activity with a start point but no route yet: a dot on the map. */
export interface MapPoint extends ActivityRow {
  latitude: number
  longitude: number
}

export interface Bounds {
  south: number
  west: number
  north: number
  east: number
}

export interface MapRoutes {
  routes: MapRoute[]
  points: MapPoint[]
  places: MapPlace[] // activities without GPS, grouped on their place
  bounds: Bounds | null // around every matching activity
  total: number
}

export interface MapQuery {
  sport?: SportGroup
  days?: number
  min_km?: number
  max_km?: number
  bbox?: string // "west,south,east,north"
  zoom?: number
}

export type PlaceRole = 'strength_default' | 'other_default'

export interface Place {
  id: number
  name: string
  latitude: number
  longitude: number
  city: string | null
  role: PlaceRole | null
  chosen_count: number
}

export interface PlaceInput {
  name?: string
  latitude?: number
  longitude?: number
  city?: string | null
  role?: PlaceRole | null
}

/** Aligned series: index i of each list is the same moment (null = no value). */
export interface ActivitySeries {
  time_s: number[]
  distance_m: (number | null)[]
  altitude_m: (number | null)[]
  heartrate: (number | null)[]
  speed_mps: (number | null)[]
  latlng: ([number, number] | null)[]
  watts: (number | null)[] // indoor bike: power, merged from the bike's recording
  cadence: (number | null)[]
}

/** Best average power over `seconds`, with the heart rate during that effort. */
export interface PowerEffort {
  seconds: number
  watts: number
  average_hr: number | null
}

export interface ActivityDetail {
  id: number
  name: string
  sport_type: string
  sport: SportGroup
  category: Category
  source: string
  start_time: string
  elapsed_time_s: number
  moving_time_s: number | null
  distance_m: number | null
  elevation_gain_m: number | null
  average_speed_mps: number | null
  max_speed_mps: number | null
  average_heartrate: number | null
  max_heartrate: number | null
  average_cadence: number | null
  hidden: boolean
  polyline: string | null
  place: { id: number; name: string; latitude: number; longitude: number; chosen: boolean } | null
  series: ActivitySeries
  efforts: PowerEffort[]
}

export interface CalendarActivity {
  id: number
  day: string // local day, "2026-11-24"
  sport: SportGroup
  name: string
  duration_s: number
}

export interface ActivityCalendar {
  streak_weeks: number // consecutive weeks with at least one activity
  today: string
  monday: string // Monday of the current week
  activities: CalendarActivity[]
}

export const fetchActivityCalendar = () =>
  request<ActivityCalendar>('GET', '/api/activity-calendar')

export const fetchMapRoutes = (query: MapQuery) =>
  request<MapRoutes>('GET', `/api/map/routes${queryString(query)}`)

export const fetchActivity = (id: number) => request<ActivityDetail>('GET', `/api/activities/${id}`)

export const setActivityPlace = (id: number, placeId: number | null) =>
  sendJson<ActivityDetail>('PATCH', `/api/activities/${id}/place`, { place_id: placeId })

export const fetchPlaces = () => request<Place[]>('GET', '/api/places')

export const createPlace = (place: PlaceInput) => sendJson<Place>('POST', '/api/places', place)

export const updatePlace = (id: number, place: PlaceInput) =>
  sendJson<Place>('PATCH', `/api/places/${id}`, place)

export const deletePlace = (id: number) => request<void>('DELETE', `/api/places/${id}`)

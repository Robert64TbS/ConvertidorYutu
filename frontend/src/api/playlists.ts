import { request } from './client'
import type { Job, OutputFormat } from './jobs'

export interface PlaylistItem {
  id: string
  title: string
  duration: number | null
  thumbnail: string
  /** false si es privado, se borró o es un en vivo */
  available: boolean
  too_long: boolean
}

export interface Playlist {
  id: string
  title: string
  channel: string | null
  /** Videos que tiene la lista en YouTube (puede ser más que los que se muestran) */
  total: number
  /** La lista tiene más videos de los que se muestran (max_listed) */
  truncated: boolean
  /** Cuántos se pueden marcar y convertir de una vez */
  max_items: number
  /** Cuántos se muestran como máximo */
  max_listed: number
  max_duration: number
  items: PlaylistItem[]
}

export function getPlaylist(url: string, signal?: AbortSignal): Promise<Playlist> {
  return request<Playlist>(`/playlist?url=${encodeURIComponent(url)}`, { signal })
}

/** Formato y calidad valen para todos los videos; el recorte y las etiquetas no existen aquí. */
export interface BatchRequest {
  list_id: string
  video_ids: string[]
  format: OutputFormat
  quality: string | null
  normalize: boolean
}

export interface BatchItem {
  video_id: string
  title: string
  /** null si el trabajo ya venció */
  job: Job | null
}

export interface Batch {
  id: string
  title: string
  format: OutputFormat
  items: BatchItem[]
  /** El ZIP con todos, si ya se pidió */
  zip: Job | null
}

export function createBatch(payload: BatchRequest): Promise<Batch> {
  return request<Batch>('/batches', { method: 'POST', body: JSON.stringify(payload) })
}

export function getBatch(id: string): Promise<Batch> {
  return request<Batch>(`/batches/${id}`)
}

export function createBatchZip(id: string): Promise<Batch> {
  return request<Batch>(`/batches/${id}/zip`, { method: 'POST' })
}

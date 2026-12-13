/** Funciones puras de las listas de reproducción: selección y avance del lote. */

import type { Job } from '../api/jobs'
import type { Batch, PlaylistItem } from '../api/playlists'

/** Videos que se pueden marcar: disponibles y no más largos que el máximo. */
export function selectableIds(items: PlaylistItem[]): string[] {
  return items.filter((item) => item.available && !item.too_long).map((item) => item.id)
}

/** Marca o desmarca un video, conservando el orden de la lista. */
export function toggleId(selected: string[], id: string, order: string[]): string[] {
  const next = new Set(selected)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  return order.filter((item) => next.has(item))
}

/** Por qué un video no tiene casilla, o null si se puede elegir. */
export function unavailableReason(item: PlaylistItem, maxMinutes: number): string | null {
  if (!item.available) return 'No disponible'
  if (item.too_long) return `Dura más de ${maxMinutes} min`
  return null
}

export type ItemState = 'espera' | 'descargando' | 'convirtiendo' | 'listo' | 'error' | 'vencido'

export function itemState(job: Job | null): ItemState {
  if (!job) return 'vencido'
  if (job.status === 'finished') return 'listo'
  if (job.status === 'failed') return 'error'
  if (job.stage === 'downloading') return 'descargando'
  if (job.stage === 'converting') return 'convirtiendo'
  return 'espera'
}

export const ITEM_STATE_TEXT: Record<ItemState, string> = {
  espera: 'En espera',
  descargando: 'Descargando',
  convirtiendo: 'Convirtiendo',
  listo: 'Listo',
  error: 'No se pudo',
  vencido: 'Ya venció',
}

/** Avance de un video, 0-100 (los que terminaron, bien o mal, cuentan como 100). */
export function itemPercent(job: Job | null): number {
  const state = itemState(job)
  if (state === 'listo' || state === 'error' || state === 'vencido') return 100
  if (state === 'convirtiendo') return 99
  return Math.round(Math.min(99, Math.max(0, job?.progress ?? 0)))
}

export interface BatchSummary {
  total: number
  done: number
  failed: number
  /** Ya no queda ningún video en espera ni convirtiéndose */
  ended: boolean
  percent: number
}

export function summarizeBatch(batch: Batch | null): BatchSummary {
  const items = batch?.items ?? []
  const states = items.map((item) => itemState(item.job))
  const done = states.filter((s) => s === 'listo').length
  const failed = states.filter((s) => s === 'error' || s === 'vencido').length
  const percent = items.length
    ? Math.round(items.reduce((sum, item) => sum + itemPercent(item.job), 0) / items.length)
    : 0
  return { total: items.length, done, failed, ended: items.length > 0 && done + failed === items.length, percent }
}

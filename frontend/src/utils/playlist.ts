/** Funciones puras de las listas de reproducción: selección y avance del lote. */

import type { Job } from '../api/jobs'
import type { Batch, PlaylistItem } from '../api/playlists'

/** Videos que se pueden marcar: disponibles y no más largos que el máximo. */
export function selectableIds(items: PlaylistItem[]): string[] {
  return items.filter((item) => item.available && !item.too_long).map((item) => item.id)
}

/** Los primeros `max` videos que se pueden marcar, en el orden de la lista. */
export function firstIds(selectable: string[], max: number): string[] {
  return selectable.slice(0, Math.max(0, max))
}

/**
 * Marca o desmarca un video, conservando el orden de la lista. Si ya hay `max` marcados,
 * no marca otro (devuelve la misma selección): primero hay que quitar uno.
 */
export function toggleId(selected: string[], id: string, order: string[], max = Infinity): string[] {
  const next = new Set(selected)
  if (next.has(id)) next.delete(id)
  else if (next.size >= max) return selected
  else next.add(id)
  return order.filter((item) => next.has(item))
}

/** Cuántos se pueden marcar a la vez: el tope por lista o los que hay, lo que sea menor. */
export function selectionLimit(selectableCount: number, max: number): number {
  return Math.min(selectableCount, max)
}

/** "12 de 25 seleccionados" */
export function selectionCountText(count: number, selectableCount: number, max: number): string {
  return `${count} de ${selectionLimit(selectableCount, max)} seleccionados`
}

/** Texto del botón que marca o quita todo. Si la lista pasa del tope, dice cuántos marca. */
export function selectAllLabel(count: number, selectableCount: number, max: number): string {
  const limit = selectionLimit(selectableCount, max)
  if (limit > 0 && count >= limit) return 'Quitar todos'
  return selectableCount > max ? `Seleccionar los primeros ${max}` : 'Seleccionar todos'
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

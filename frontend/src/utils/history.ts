/** Conversiones recientes, guardadas solo en este navegador (localStorage). */

import type { OutputFormat } from '../api/jobs'

export interface HistoryEntry {
  id: string
  title: string
  format: OutputFormat
  fileName: string | null
  size: number | null
  /** Fecha ISO en que el servidor borra el archivo */
  expiresAt: string | null
  finishedAt: string
  /** Enlace del video, para volver a convertirlo (no existe en archivos propios) */
  url: string | null
}

export const HISTORY_KEY = 'convertidor:historial'
export const HISTORY_MAX = 10

type Storage = Pick<globalThis.Storage, 'getItem' | 'setItem'>

export function readHistory(storage: Storage): HistoryEntry[] {
  try {
    const parsed = JSON.parse(storage.getItem(HISTORY_KEY) ?? '[]')
    return Array.isArray(parsed) ? (parsed as HistoryEntry[]) : []
  } catch {
    return []
  }
}

/** Agrega al principio (sin repetir el mismo trabajo) y guarda como máximo HISTORY_MAX. */
export function addToHistory(storage: Storage, entry: HistoryEntry): HistoryEntry[] {
  const list = [entry, ...readHistory(storage).filter((e) => e.id !== entry.id)].slice(0, HISTORY_MAX)
  try {
    storage.setItem(HISTORY_KEY, JSON.stringify(list))
  } catch {
    // Navegación privada o almacenamiento lleno: el historial es opcional
  }
  return list
}

/** Minutos que faltan para que venza (0 si ya venció, null si no se sabe). */
export function minutesLeft(entry: Pick<HistoryEntry, 'expiresAt'>, now = Date.now()): number | null {
  if (!entry.expiresAt) return null
  const ms = new Date(entry.expiresAt).getTime() - now
  return Number.isNaN(ms) ? null : Math.max(0, Math.ceil(ms / 60_000))
}

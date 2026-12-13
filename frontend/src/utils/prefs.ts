/** Recuerda el último formato y la calidad elegida para cada uno (localStorage). */

import type { OutputFormat } from '../api/jobs'

export interface Prefs {
  format: OutputFormat
  quality: Partial<Record<OutputFormat, string>>
}

export const PREFS_KEY = 'convertidor:preferencias'
const FORMATS: OutputFormat[] = ['mp3', 'm4a', 'mp4']

type Storage = Pick<globalThis.Storage, 'getItem' | 'setItem'>

export function readPrefs(storage: Storage): Prefs {
  try {
    const raw = JSON.parse(storage.getItem(PREFS_KEY) ?? '{}') as Partial<Prefs>
    return {
      format: FORMATS.includes(raw.format as OutputFormat) ? (raw.format as OutputFormat) : 'mp3',
      quality: typeof raw.quality === 'object' && raw.quality ? raw.quality : {},
    }
  } catch {
    return { format: 'mp3', quality: {} }
  }
}

export function savePrefs(storage: Storage, prefs: Prefs): void {
  try {
    storage.setItem(PREFS_KEY, JSON.stringify(prefs))
  } catch {
    // Opcional: si no se puede guardar, se usa lo recomendado
  }
}

/** La calidad recordada si este video la tiene; si no, la recomendada. */
export function pickQuality(remembered: string | undefined, available: string[], recommended: string | null) {
  return remembered && available.includes(remembered) ? remembered : recommended
}

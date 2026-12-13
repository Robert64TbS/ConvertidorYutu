import { formatDuration, parseTime } from './youtube'

export interface Clip {
  start: number
  end: number
  length: number
  /** true si el tramo cubre todo el video (no hace falta recortar) */
  whole: boolean
}

const TIME_HINT = 'Escríbelo como minutos:segundos, por ejemplo 1:30.'

/**
 * Valida el tramo escrito en "Desde" y "Hasta" contra la duración del video.
 * Devuelve el tramo o un mensaje que dice qué corregir. `duration` es 0 si no se conoce.
 */
export function resolveClip(
  startText: string,
  endText: string,
  duration: number,
  maxDuration: number,
): { clip: Clip | null; error: string | null } {
  const start = parseTime(startText)
  if (start === null) return { clip: null, error: `No entendimos el inicio. ${TIME_HINT}` }
  const end = endText.trim() ? parseTime(endText) : duration || null
  if (end === null) return { clip: null, error: `No entendimos el final. ${TIME_HINT}` }
  if (duration && start >= duration)
    return { clip: null, error: `El video dura ${formatDuration(duration)}. Elige un inicio antes de ese momento.` }
  if (duration && end > duration)
    return {
      clip: null,
      error: `El video dura ${formatDuration(duration)}. Elige un final igual o antes de ese momento.`,
    }
  if (end - start < 1) return { clip: null, error: 'El final tiene que ir después del inicio.' }
  const length = end - start
  if (maxDuration && length > maxDuration)
    return {
      clip: null,
      error: `La parte elegida dura más de ${Math.floor(maxDuration / 60)} minutos. Elige una más corta.`,
    }
  return { clip: { start, end, length, whole: start === 0 && !!duration && end >= duration }, error: null }
}

/** Ventana de la barra al acercar: el tramo con un margen a cada lado, dentro del video. */
export function zoomWindow(start: number, end: number, duration: number, margin = 30): [number, number] {
  const min = Math.max(0, Math.floor(start - margin))
  const max = Math.min(duration, Math.ceil(end + margin))
  return [min, Math.max(min + 1, max)]
}

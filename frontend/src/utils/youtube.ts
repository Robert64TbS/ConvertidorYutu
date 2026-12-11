const HOSTS = new Set(['youtube.com', 'www.youtube.com', 'm.youtube.com', 'music.youtube.com', 'youtu.be'])

/** Devuelve la URL normalizada si es de YouTube, o null. Acepta enlaces sin "https://". */
export function normalizeYoutubeUrl(text: string): string | null {
  const value = text.trim()
  if (!value) return null
  const withProtocol = /^[a-z]+:\/\//i.test(value) ? value : `https://${value}`
  try {
    const url = new URL(withProtocol)
    return HOSTS.has(url.hostname.toLowerCase()) ? url.toString() : null
  } catch {
    return null
  }
}

/**
 * Lee un tiempo escrito por la persona: "1:30" -> 90, "1:02:05" -> 3725, "90" -> 90.
 * Acepta también "1.30" o "1,30" (teclados de celular). Devuelve null si no se entiende.
 */
export function parseTime(text: string): number | null {
  const value = text.trim().replace(/[.,]/g, ':')
  if (!/^\d{1,5}(:\d{1,2}){0,2}$/.test(value)) return null
  const parts = value.split(':').map(Number)
  if (parts.slice(1).some((p) => p >= 60)) return null
  return parts.reduce((total, p) => total * 60 + p, 0)
}

/** Como formatDuration, pero 0 -> "0:00" (para tiempos dentro del video). */
export function formatClock(seconds: number): string {
  return formatDuration(Math.max(0, Math.floor(seconds))) || '0:00'
}

/** 222 -> "3:42", 3725 -> "1:02:05" */
export function formatDuration(seconds: number | null): string {
  if (!seconds) return ''
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = Math.floor(seconds % 60)
  const mm = h ? String(m).padStart(2, '0') : String(m)
  return `${h ? `${h}:` : ''}${mm}:${String(s).padStart(2, '0')}`
}

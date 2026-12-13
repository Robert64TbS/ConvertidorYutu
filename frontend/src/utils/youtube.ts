const HOSTS = new Set(['youtube.com', 'www.youtube.com', 'm.youtube.com', 'music.youtube.com', 'youtu.be'])
const ID_RE = /^[A-Za-z0-9_-]{11}$/
/** Rutas de youtube.com que llevan el ID en el segundo segmento */
const ID_PATHS = new Set(['shorts', 'embed', 'live', 'v'])

/**
 * Video de ejemplo con licencia libre (Big Buck Bunny, Blender Foundation, CC BY 3.0),
 * para probar la página sin buscar un enlace.
 */
export const EXAMPLE_VIDEO_URL = 'https://www.youtube.com/watch?v=aqz-KE-bpKQ'

function parse(text: string): URL | null {
  const value = text.trim()
  if (!value) return null
  const withProtocol = /^[a-z]+:\/\//i.test(value) ? value : `https://${value}`
  try {
    const url = new URL(withProtocol)
    return HOSTS.has(url.hostname.toLowerCase()) ? url : null
  } catch {
    return null
  }
}

/** ID de 11 caracteres del enlace (watch, youtu.be, shorts, embed, live), o null. */
export function videoIdFrom(text: string): string | null {
  const url = parse(text)
  if (!url) return null
  const parts = url.pathname.split('/').filter(Boolean)
  let candidate: string | null | undefined = null
  if (url.hostname.toLowerCase() === 'youtu.be') candidate = parts[0]
  else if (parts[0] === 'watch') candidate = url.searchParams.get('v')
  else if (parts.length >= 2 && ID_PATHS.has(parts[0]!)) candidate = parts[1]
  return candidate && ID_RE.test(candidate) ? candidate : null
}

const LIST_RE = /^[A-Za-z0-9_-]{10,64}$/

/**
 * ID de la lista de reproducción (`list=`), o null. Hay que leerlo antes de normalizar el
 * enlace, que lo quita. "WL" (Ver más tarde) y "LL" (Me gusta) son privadas y quedan fuera.
 */
export function playlistIdFrom(text: string): string | null {
  const candidate = parse(text)?.searchParams.get('list')
  return candidate && LIST_RE.test(candidate) ? candidate : null
}

/** Los Mix de YouTube (`list=RD…`) los arma YouTube solo y cambian cada vez: no se bajan como lista. */
export function isMixList(listId: string | null): boolean {
  return !!listId?.startsWith('RD')
}

export const MIX_NOTICE =
  'Este enlace viene de un Mix de YouTube. Los Mix cambian cada vez y no se pueden bajar como lista, así que se convierte solo este video.'

/**
 * Devuelve el enlace limpio si es de YouTube (solo el video, sin listas ni tiempos), o null.
 * Acepta enlaces sin "https://". Si no encuentra el ID, devuelve el enlace tal cual.
 */
export function normalizeYoutubeUrl(text: string): string | null {
  const url = parse(text)
  if (!url) return null
  const id = videoIdFrom(text)
  return id ? `https://www.youtube.com/watch?v=${id}` : url.toString()
}

/**
 * Segundo de inicio que trae el enlace (?t=95, ?t=1m35s, &start=95), o null.
 * YouTube lo agrega al tocar "Compartir" con "Empezar en".
 */
export function parseStartParam(text: string): number | null {
  const url = parse(text)
  const raw = url?.searchParams.get('t') ?? url?.searchParams.get('start')
  if (!raw) return null
  if (/^\d+s?$/.test(raw)) return Number.parseInt(raw, 10) || null
  const match = /^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$/.exec(raw)
  if (!match || !match[0]) return null
  const [, h = '0', m = '0', s = '0'] = match
  return Number(h) * 3600 + Number(m) * 60 + Number(s) || null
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

/** 3_456_789 -> "3,3 MB" */
export function formatBytes(bytes: number | null | undefined): string {
  if (!bytes) return ''
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  const mb = bytes / (1024 * 1024)
  return `${mb.toLocaleString('es-PE', { maximumFractionDigits: mb < 10 ? 1 : 0 })} MB`
}

/** Hora local para "Disponible hasta las 3:45 p. m." */
export function formatTime(date: Date): string {
  return date.toLocaleTimeString('es-PE', { hour: 'numeric', minute: '2-digit' })
}

/** Etiquetas que suelen sobrar en los títulos de videoclips */
const NOISE =
  /\s*[([](?:official\s*(?:music\s*)?(?:video|audio|lyric(?:s)?\s*video|visualizer)|video\s*oficial|audio\s*oficial|lyrics?|letra|hd|4k|videoclip)[)\]]\s*/gi

/**
 * Propone título y artista para las etiquetas del audio:
 * "Artista - Canción (Official Video)" -> { artist: "Artista", title: "Canción" }.
 * Sin guion, el artista es el canal (sin " - Topic" ni "VEVO").
 */
export function splitTitle(rawTitle: string, channel: string | null): { title: string; artist: string } {
  const clean = rawTitle.replace(NOISE, ' ').replace(/\s+/g, ' ').trim() || rawTitle.trim()
  const dash = /\s[-–—]\s/.exec(clean)
  if (dash) {
    const artist = clean.slice(0, dash.index).trim()
    const title = clean.slice(dash.index + dash[0].length).trim()
    if (artist && title) return { artist, title }
  }
  const artist = (channel ?? '').replace(/\s*-\s*Topic$/i, '').replace(/VEVO$/i, '').trim()
  return { title: clean, artist }
}

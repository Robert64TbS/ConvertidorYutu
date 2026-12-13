import type { OutputFormat } from '../api/jobs'
import type { Clip } from './clip'
import { formatClock } from './youtube'

/** Lo que el resumen del paso 3 necesita saber de lo elegido en el paso 2. */
export interface SummaryInput {
  format: OutputFormat
  quality: { label: string; detail?: string } | null
  part: 'todo' | 'capitulo' | 'parte'
  chapterTitle: string | null
  clip: Clip | null
  /** Cuántos videos de la lista están marcados; null si es un video suelto */
  listCount: number | null
}

const FORMAT_NAME: Record<OutputFormat, string> = { mp3: 'MP3', m4a: 'M4A', mp4: 'MP4' }

/**
 * Lo elegido en frases cortas, para confirmarlo justo antes de convertir:
 * ["MP3", "Alta (192 kbps)", "Video completo"].
 */
export function choiceSummary(input: SummaryInput): string[] {
  const items: string[] = []
  if (input.listCount !== null) items.push(input.listCount === 1 ? '1 video' : `${input.listCount} videos`)
  items.push(FORMAT_NAME[input.format])

  if (input.quality) {
    items.push(input.quality.detail ? `${input.quality.label} (${input.quality.detail})` : input.quality.label)
  } else if (input.format === 'm4a') {
    items.push('Calidad original')
  }

  // Las listas siempre van completas: el recorte es solo para videos sueltos
  if (input.listCount !== null) return items

  if (input.part === 'capitulo') {
    items.push(input.chapterTitle ? `Capítulo: ${input.chapterTitle}` : 'Un capítulo')
  } else if (input.part === 'parte' && input.clip && !input.clip.whole) {
    items.push(`De ${formatClock(input.clip.start)} a ${formatClock(input.clip.end)}`)
  } else if (input.part === 'parte') {
    items.push('Una parte')
  } else {
    items.push('Video completo')
  }
  return items
}

import { computed, inject, provide, reactive, ref, watch, type InjectionKey } from 'vue'
import type { OutputFormat } from '../api/jobs'
import { useConversion } from './useConversion'
import { formatClock, formatDuration, parseTime } from '../utils/youtube'
import { useVideoInfo } from './useVideoInfo'

export interface ChoiceOption<V extends string = string> {
  value: V
  label: string
  detail?: string
  recommended?: boolean
}

export type StepState = 'active' | 'done' | 'pending'

export const FORMAT_OPTIONS: ChoiceOption<OutputFormat>[] = [
  { value: 'mp3', label: 'Solo audio', detail: 'MP3 · para escuchar música' },
  { value: 'mp4', label: 'Video', detail: 'MP4 · con imagen y sonido' },
]

export type PartChoice = 'todo' | 'parte'

export const PART_OPTIONS: ChoiceOption<PartChoice>[] = [
  { value: 'todo', label: 'Todo el video', detail: 'De principio a fin' },
  { value: 'parte', label: 'Solo una parte', detail: 'Tú eliges desde y hasta' },
]

const TIME_HINT = 'Escríbelo como minutos:segundos, por ejemplo 1:30.'

interface Clip {
  start: number
  end: number
  length: number
  /** true si el tramo cubre todo el video (no hace falta recortar) */
  whole: boolean
}

/**
 * Toda la lógica del convertidor, independiente de la skin.
 * App.vue la crea una vez y las vistas (clásica y retro) la leen con useConverterState().
 */
function createConverter() {
  const text = ref('')
  const { info, url, loading, error: infoError } = useVideoInfo(text)
  const conversion = useConversion()

  const format = ref<OutputFormat>('mp3')
  const quality = ref<string | null>(null)

  const qualityOptions = computed<ChoiceOption[]>(() => {
    if (!info.value) return []
    const isAudio = format.value === 'mp3'
    const list = isAudio ? info.value.audio_qualities : info.value.video_qualities
    const recommended = isAudio ? info.value.default_audio_quality : info.value.default_video_quality
    return list.map((q) => ({ value: q.id, label: q.label, detail: q.detail, recommended: q.id === recommended }))
  })

  // Al cambiar de video o formato, marcamos la calidad recomendada
  watch([info, format], () => {
    if (!info.value) {
      quality.value = null
      return
    }
    quality.value = format.value === 'mp3' ? info.value.default_audio_quality : info.value.default_video_quality
  })

  // --- Recorte: todo el video o solo una parte ---------------------------
  const part = ref<PartChoice>('todo')
  const startText = ref('0:00')
  const endText = ref('')

  // Con un video nuevo empezamos con el video completo. Si es demasiado largo,
  // marcamos "Solo una parte" con el máximo permitido, para que se pueda convertir igual.
  watch(info, (value) => {
    const duration = value?.duration ?? 0
    const tooLong = !!value?.too_long
    part.value = tooLong ? 'parte' : 'todo'
    startText.value = '0:00'
    endText.value = formatDuration(tooLong ? value!.max_duration : duration)
  })

  const maxMinutes = computed(() => Math.floor((info.value?.max_duration ?? 0) / 60))

  /** El tramo elegido, o un mensaje que dice qué corregir. Solo aplica con "Solo una parte". */
  const clipResult = computed<{ clip: Clip | null; error: string | null }>(() => {
    if (!info.value || part.value === 'todo') return { clip: null, error: null }
    const duration = info.value.duration ?? 0
    const start = parseTime(startText.value)
    if (start === null) return { clip: null, error: `No entendimos el inicio. ${TIME_HINT}` }
    const end = endText.value.trim() ? parseTime(endText.value) : duration || null
    if (end === null) return { clip: null, error: `No entendimos el final. ${TIME_HINT}` }
    if (duration && start >= duration)
      return {
        clip: null,
        error: `El video dura ${formatDuration(duration)}. Elige un inicio antes de ese momento.`,
      }
    if (duration && end > duration)
      return {
        clip: null,
        error: `El video dura ${formatDuration(duration)}. Elige un final igual o antes de ese momento.`,
      }
    if (end - start < 1) return { clip: null, error: 'El final tiene que ir después del inicio.' }
    const length = end - start
    if (length > info.value.max_duration)
      return {
        clip: null,
        error: `La parte elegida dura más de ${maxMinutes.value} minutos. Elige una más corta.`,
      }
    return { clip: { start, end, length, whole: start === 0 && !!duration && end >= duration }, error: null }
  })

  /**
   * El tramo como números, para la barra del reproductor. Si un campo tiene algo que
   * no se entiende, usa el extremo del video para que la barra siga funcionando.
   */
  const clipRange = computed<[number, number]>(() => {
    const duration = info.value?.duration ?? 0
    const start = Math.min(parseTime(startText.value) ?? 0, duration)
    const end = Math.min(endText.value.trim() ? (parseTime(endText.value) ?? duration) : duration, duration)
    return [start, Math.max(start, end)]
  })

  function setClipStart(seconds: number) {
    startText.value = formatClock(seconds)
  }

  function setClipEnd(seconds: number) {
    endText.value = formatClock(seconds)
  }

  const clip = computed(() => clipResult.value.clip)
  const clipError = computed(() => clipResult.value.error)
  const clipLengthText = computed(() => (clip.value ? formatDuration(clip.value.length) || '0:00' : ''))

  // Si cambian el enlace o las opciones, el resultado anterior ya no aplica
  watch([text, format, quality, part, startText, endText], () => {
    if (!conversion.busy.value) conversion.reset()
  })

  const hasInfo = computed(() => info.value !== null)
  const jobActive = computed(() => conversion.job.value !== null || conversion.busy.value)
  const finished = computed(() => conversion.job.value?.status === 'finished')

  const blockedReason = computed(() => {
    if (!info.value) return 'Primero pega el enlace de un video en el paso 1.'
    if (part.value === 'todo' && info.value.too_long)
      return `Este video es demasiado largo para convertirlo completo. Elige “Solo una parte” de hasta ${maxMinutes.value} minutos.`
    if (clipError.value) return 'Revisa la parte del video que elegiste en el paso 2.'
    if (format.value === 'mp4' && qualityOptions.value.length === 0)
      return 'Este video no tiene una versión en video disponible. Prueba con “Solo audio”.'
    return null
  })

  const canConvert = computed(() => blockedReason.value === null && !conversion.busy.value)

  const steps = computed<[StepState, StepState, StepState]>(() => [
    hasInfo.value ? 'done' : 'active',
    !hasInfo.value ? 'pending' : jobActive.value ? 'done' : 'active',
    finished.value ? 'done' : hasInfo.value ? 'active' : 'pending',
  ])

  function convert() {
    if (!url.value || !canConvert.value) return
    // Solo mandamos el recorte si de verdad corta algo
    const range = clip.value && !clip.value.whole ? { start: clip.value.start, end: clip.value.end } : {}
    conversion.start({ url: url.value, format: format.value, quality: quality.value, ...range })
  }

  function startOver() {
    conversion.reset()
    text.value = ''
    format.value = 'mp3'
    part.value = 'todo'
  }

  return {
    text,
    info,
    loading,
    infoError,
    format,
    quality,
    qualityOptions,
    part,
    startText,
    endText,
    clip,
    clipError,
    clipLengthText,
    clipRange,
    setClipStart,
    setClipEnd,
    maxMinutes,
    hasInfo,
    finished,
    blockedReason,
    canConvert,
    steps,
    job: conversion.job,
    jobError: conversion.error,
    busy: conversion.busy,
    convert,
    startOver,
  }
}

export type ConverterState = ReturnType<typeof useConverterProvider>

const KEY: InjectionKey<ConverterState> = Symbol('converter')

/** Llamar una sola vez, en App.vue. */
export function useConverterProvider() {
  const state = reactive(createConverter())
  provide(KEY, state)
  return state
}

export function useConverterState(): ConverterState {
  const state = inject(KEY)
  if (!state) throw new Error('useConverterState() necesita useConverterProvider() en App.vue')
  return state
}

import { useIntervalFn, useNow } from '@vueuse/core'
import { computed, inject, nextTick, provide, reactive, ref, watch, type InjectionKey } from 'vue'
import type { ConvertOptions, OutputFormat } from '../api/jobs'
import { fileUrl } from '../api/jobs'
import { resolveClip } from '../utils/clip'
import { addToHistory, minutesLeft, readHistory, type HistoryEntry } from '../utils/history'
import { pickQuality, readPrefs, savePrefs } from '../utils/prefs'
import {
  EXAMPLE_VIDEO_URL,
  formatBytes,
  formatClock,
  formatDuration,
  formatTime,
  parseStartParam,
  parseTime,
  splitTitle,
} from '../utils/youtube'
import { readSaved, useConversion } from './useConversion'
import { useLocalFile } from './useLocalFile'
import { useVideoInfo } from './useVideoInfo'

export interface ChoiceOption<V extends string = string> {
  value: V
  label: string
  detail?: string
  recommended?: boolean
  /** Etiqueta corta junto al nombre, por ejemplo "Nuevo" */
  badge?: string
}

export type StepState = 'active' | 'done' | 'pending'

export const FORMAT_OPTIONS: ChoiceOption<OutputFormat>[] = [
  { value: 'mp3', label: 'Solo audio (MP3)', detail: 'Funciona en cualquier reproductor' },
  { value: 'm4a', label: 'Audio original (M4A)', detail: 'Sin recodificar: más rápido y liviano', badge: 'Nuevo' },
  { value: 'mp4', label: 'Video (MP4)', detail: 'Con imagen y sonido' },
]

/** Nombre corto del formato (botones segmentados en el celular y la pantalla retro) */
export const FORMAT_SHORT: Record<OutputFormat, string> = { mp3: 'MP3', m4a: 'M4A', mp4: 'MP4' }

export type PartChoice = 'todo' | 'capitulo' | 'parte'

export const PART_OPTIONS: ChoiceOption<PartChoice>[] = [
  { value: 'todo', label: 'Todo', detail: 'De principio a fin' },
  { value: 'capitulo', label: 'Un capítulo', detail: 'Toca uno de la lista' },
  { value: 'parte', label: 'Una parte', detail: 'Tú eliges desde y hasta' },
]

export type Source = 'enlace' | 'archivo'

/** Lo que se guarda para retomar la conversión al recargar la página */
interface SavedContext {
  url: string | null
  format: OutputFormat
  quality: string | null
  part: PartChoice
  startText: string
  endText: string
}

const AUDIO_NOTE = 'YouTube guarda el audio en unos 160 kbps: subir a 320 no suena mejor, solo pesa el doble.'
const VIDEO_NOTE = 'A mayor calidad, el archivo pesa más y tarda más en descargarse.'
const M4A_NOTE = 'Se guarda el sonido tal como está en YouTube, sin perder calidad.'

/**
 * Toda la lógica del convertidor, independiente de la skin.
 * App.vue la crea una vez y las vistas (clásica y retro) la leen con useConverterState().
 */
function createConverter() {
  // --- Paso 1: un enlace o un archivo propio -------------------------------
  const source = ref<Source>('enlace')
  const text = ref('')
  const file = ref<File | null>(null)
  const link = useVideoInfo(text)
  const local = useLocalFile(file)
  const conversion = useConversion()

  const info = computed(() => (source.value === 'enlace' ? link.info.value : local.info.value))
  const loading = computed(() => (source.value === 'enlace' ? link.loading.value : local.loading.value))
  const infoError = computed(() => (source.value === 'enlace' ? link.error.value : local.error.value))
  const url = link.url
  const localUrl = local.objectUrl

  // Pegar con un botón (si el navegador lo permite)
  const canPaste = typeof navigator !== 'undefined' && typeof navigator.clipboard?.readText === 'function'
  const pasteError = ref<string | null>(null)
  async function paste() {
    pasteError.value = null
    try {
      const value = (await navigator.clipboard.readText()).trim()
      if (value) text.value = value
      else pasteError.value = 'No hay nada copiado. En YouTube, toca Compartir y luego Copiar enlace.'
    } catch {
      pasteError.value = 'Tu navegador no nos dejó leer lo copiado. Mantén presionado el campo y elige Pegar.'
    }
  }

  function tryExample() {
    source.value = 'enlace'
    text.value = EXAMPLE_VIDEO_URL
  }

  function chooseFile(value: File | null) {
    source.value = 'archivo'
    file.value = value
  }

  // --- Paso 2: formato y calidad (se recuerda la última elección) ----------
  const prefs = readPrefs(localStorage)
  const format = ref<OutputFormat>(prefs.format)
  const quality = ref<string | null>(null)
  const isAudio = computed(() => format.value !== 'mp4')

  const qualityOptions = computed<ChoiceOption[]>(() => {
    if (!info.value || format.value === 'm4a') return []
    const audio = format.value === 'mp3'
    const list = audio ? info.value.audio_qualities : info.value.video_qualities
    const recommended = audio ? info.value.default_audio_quality : info.value.default_video_quality
    return list.map((q) => ({ value: q.id, label: q.label, detail: q.detail, recommended: q.id === recommended }))
  })

  const qualityNote = computed(() => {
    if (!info.value) return null
    if (format.value === 'mp4') return VIDEO_NOTE
    if (source.value === 'archivo') return null
    return format.value === 'mp3' ? AUDIO_NOTE : M4A_NOTE
  })

  // Al cambiar de video o formato, marcamos la calidad recordada o la recomendada
  watch([info, format], () => {
    if (!info.value || format.value === 'm4a') {
      quality.value = null
      return
    }
    const audio = format.value === 'mp3'
    const ids = qualityOptions.value.map((q) => q.value)
    const recommended = audio ? info.value.default_audio_quality : info.value.default_video_quality
    quality.value = pickQuality(prefs.quality[format.value], ids, recommended)
  })

  watch(format, (value) => {
    prefs.format = value
    savePrefs(localStorage, prefs)
  })
  watch(quality, (value) => {
    if (!info.value || !value) return
    prefs.quality[format.value] = value
    savePrefs(localStorage, prefs)
  })

  // --- Recorte: todo, un capítulo o una parte -----------------------------
  const part = ref<PartChoice>('todo')
  const startText = ref('0:00')
  const endText = ref('')
  const chapters = computed(() => info.value?.chapters ?? [])
  const chapterIndex = ref<number | null>(null)

  const partOptions = computed(() =>
    PART_OPTIONS.filter((o) => o.value !== 'capitulo' || chapters.value.length > 1),
  )

  // Con un video nuevo empezamos con el video completo. Si es demasiado largo,
  // marcamos "Una parte" con el máximo permitido, para que se pueda convertir igual.
  watch(info, (value) => {
    const duration = value?.duration ?? 0
    const tooLong = !!value?.too_long
    part.value = tooLong ? 'parte' : 'todo'
    chapterIndex.value = null
    startText.value = '0:00'
    endText.value = formatDuration(tooLong ? value!.max_duration : duration)
  })

  function selectChapter(index: number) {
    const chapter = chapters.value[index]
    if (!chapter) return
    part.value = 'capitulo'
    chapterIndex.value = index
    startText.value = formatClock(chapter.start)
    endText.value = formatClock(chapter.end)
  }

  watch(part, (value, old) => {
    if (value === 'capitulo' && chapterIndex.value === null) selectChapter(0)
    if (value === 'parte' && old === 'capitulo') chapterIndex.value = null
    if (value === 'todo') chapterIndex.value = null
  })

  const maxMinutes = computed(() => Math.floor((info.value?.max_duration ?? 0) / 60))

  /** El tramo elegido, o un mensaje que dice qué corregir. Solo aplica si no es "Todo". */
  const clipResult = computed(() => {
    if (!info.value || part.value === 'todo') return { clip: null, error: null }
    return resolveClip(startText.value, endText.value, info.value.duration ?? 0, info.value.max_duration)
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
  const trimmed = computed(() => !!clip.value && !clip.value.whole)

  // --- Enlace que empieza en un momento (?t=95): se ofrece, no se aplica solo ---
  const offerDismissed = ref(false)
  const startParam = computed(() => (source.value === 'enlace' ? parseStartParam(text.value) : null))
  const startOffer = computed(() => {
    const t = startParam.value
    const duration = info.value?.duration ?? 0
    if (!t || !info.value || offerDismissed.value) return null
    if (duration && t >= duration) return null
    if (part.value === 'parte' && parseTime(startText.value) === t) return null
    return t
  })
  const startOfferText = computed(() => (startOffer.value ? formatClock(startOffer.value) : ''))

  function acceptStartOffer() {
    const t = startOffer.value
    if (t === null || !info.value) return
    const duration = info.value.duration ?? 0
    part.value = 'parte'
    startText.value = formatClock(t)
    const end = duration ? Math.min(duration, t + info.value.max_duration) : 0
    endText.value = end ? formatClock(end) : ''
    offerDismissed.value = true
  }

  function dismissStartOffer() {
    offerDismissed.value = true
  }

  watch(text, () => (offerDismissed.value = false))

  // --- Opciones extra ------------------------------------------------------
  const tagTitle = ref('')
  const tagArtist = ref('')
  const onlyMusic = ref(false)
  const normalize = ref(false)
  const fade = ref(false)
  const splitChapters = ref(false)

  watch(info, (value) => {
    const proposed = value ? splitTitle(value.title, value.channel) : { title: '', artist: '' }
    tagTitle.value = proposed.title
    tagArtist.value = proposed.artist
    onlyMusic.value = false
    splitChapters.value = false
  })

  const canEditTags = computed(() => !!info.value && isAudio.value)
  // "Solo la canción" solo aparece si SponsorBlock tiene marcado este video
  const canOnlyMusic = computed(
    () => source.value === 'enlace' && !!info.value?.has_music_marks && isAudio.value && part.value === 'todo',
  )
  const canSplitChapters = computed(() => isAudio.value && chapters.value.length > 1 && part.value === 'todo')
  const canNormalize = computed(() => !!info.value && format.value === 'mp3')
  const canFade = computed(() => canNormalize.value && trimmed.value)

  const extras = computed(() => ({
    title: canEditTags.value ? tagTitle.value.trim() || null : null,
    artist: canEditTags.value ? tagArtist.value.trim() || null : null,
    only_music: canOnlyMusic.value && onlyMusic.value,
    normalize: canNormalize.value && normalize.value,
    fade: canFade.value && fade.value,
    split_chapters: canSplitChapters.value && splitChapters.value,
  }))

  // --- Estado general ------------------------------------------------------
  /** true mientras se retoma una conversión tras recargar (no hay que borrar el resultado) */
  let restoring = false

  // Si cambian el enlace o las opciones, el resultado anterior ya no aplica
  watch([source, text, file, format, quality, part, startText, endText, extras], () => {
    if (restoring) return
    if (!conversion.busy.value) conversion.reset()
  })

  const hasInfo = computed(() => info.value !== null)
  const jobActive = computed(() => conversion.job.value !== null || conversion.busy.value)
  const finished = computed(() => conversion.job.value?.status === 'finished')

  const blockedReason = computed(() => {
    if (!info.value)
      return source.value === 'archivo'
        ? 'Primero elige un archivo en el paso 1.'
        : 'Primero pega el enlace de un video en el paso 1.'
    if (part.value === 'todo' && info.value.too_long)
      return `Este video es demasiado largo para convertirlo completo. Elige “Una parte” de hasta ${maxMinutes.value} minutos.`
    if (clipError.value) return 'Revisa la parte del video que elegiste en el paso 2.'
    if (format.value === 'mp4' && qualityOptions.value.length === 0)
      return source.value === 'archivo'
        ? 'Tu archivo es solo audio. Elige MP3 o M4A.'
        : 'Este video no tiene una versión en video disponible. Prueba con un formato de audio.'
    return null
  })

  const canConvert = computed(() => blockedReason.value === null && !conversion.busy.value)

  const steps = computed<[StepState, StepState, StepState]>(() => [
    hasInfo.value ? 'done' : 'active',
    !hasInfo.value ? 'pending' : jobActive.value ? 'done' : 'active',
    finished.value ? 'done' : hasInfo.value ? 'active' : 'pending',
  ])

  function savedContext(): SavedContext {
    return {
      url: source.value === 'enlace' ? url.value : null,
      format: format.value,
      quality: quality.value,
      part: part.value,
      startText: startText.value,
      endText: endText.value,
    }
  }

  function convert() {
    if (!canConvert.value) return
    // Solo mandamos el recorte si de verdad corta algo
    const range = trimmed.value && clip.value ? { start: clip.value.start, end: clip.value.end } : {}
    const options: ConvertOptions = {
      format: format.value,
      quality: format.value === 'm4a' ? null : quality.value,
      ...range,
      ...extras.value,
    }
    if (source.value === 'archivo') {
      if (file.value) conversion.startUpload(file.value, options, savedContext())
    } else if (url.value) {
      conversion.start({ url: url.value, ...options }, savedContext())
    }
  }

  function startOver() {
    conversion.reset()
    text.value = ''
    file.value = null
    source.value = 'enlace'
    part.value = 'todo'
    // El formato y la calidad quedan como la última vez
  }

  // --- Progreso, compartido por las dos skins -----------------------------
  const percent = computed(() => {
    if (conversion.uploadProgress.value !== null) return Math.round(conversion.uploadProgress.value)
    return Math.round(Math.min(100, Math.max(0, conversion.job.value?.progress ?? 0)))
  })

  /** false cuando no sabemos cuánto falta: se muestra una barra en movimiento */
  const percentKnown = computed(() => {
    if (conversion.uploadProgress.value !== null) return true
    const job = conversion.job.value
    if (!job) return false
    if (job.stage === 'downloading') return (job.progress ?? 0) > 0
    // Los archivos propios informan el avance de FFmpeg
    return job.stage === 'converting' && source.value === 'archivo' && (job.progress ?? 0) > 0
  })

  const stageText = computed(() => {
    if (conversion.uploadProgress.value !== null) return 'Subiendo tu archivo…'
    switch (conversion.job.value?.stage) {
      case 'queued':
        return 'Preparando…'
      case 'downloading':
        return 'Descargando el video…'
      case 'converting':
        return format.value === 'mp4' && source.value === 'enlace'
          ? 'Casi listo, uniendo audio y video…'
          : 'Convirtiendo el archivo…'
      default:
        return 'Empezando…'
    }
  })

  // --- Resultado ------------------------------------------------------------
  const result = computed(() => {
    const job = conversion.job.value
    if (!job || job.status !== 'finished') return null
    const href = fileUrl(job)
    const qualityDetail = qualityOptions.value.find((q) => q.value === quality.value)?.detail
    const length = trimmed.value && clip.value ? clip.value.length : (info.value?.duration ?? null)
    const expires = job.expires_at ? new Date(job.expires_at) : null
    const zip = !!job.file_name?.endsWith('.zip')
    return {
      href,
      fileName: job.file_name ?? job.title ?? 'archivo',
      title: job.title ?? info.value?.title ?? '',
      thumbnail: info.value?.thumbnail ?? null,
      format: format.value,
      /** "MP3 · 192 kbps · 3:42 · 5,1 MB" */
      meta: [
        zip ? 'ZIP' : FORMAT_SHORT[format.value],
        qualityDetail,
        formatDuration(length),
        formatBytes(job.file_size),
      ]
        .filter(Boolean)
        .join(' · '),
      expiresText: expires && !Number.isNaN(expires.getTime()) ? formatTime(expires) : null,
      /** Se puede escuchar o ver antes de descargar (no con un ZIP) */
      playable: !zip && !!href,
      isVideo: format.value === 'mp4',
    }
  })

  // --- Historial (solo en este navegador) ---------------------------------
  const historyList = ref<HistoryEntry[]>(readHistory(localStorage))
  const now = useNow({ scheduler: (cb) => useIntervalFn(cb, 30_000) })

  watch(
    () => conversion.job.value,
    (job) => {
      if (!job || job.status !== 'finished') return
      historyList.value = addToHistory(localStorage, {
        id: job.id,
        title: job.title ?? info.value?.title ?? 'Archivo',
        format: format.value,
        fileName: job.file_name,
        size: job.file_size,
        expiresAt: job.expires_at,
        finishedAt: new Date().toISOString(),
        url: source.value === 'enlace' ? url.value : null,
      })
    },
  )

  const history = computed(() =>
    historyList.value.map((entry) => {
      const left = minutesLeft(entry, now.value.getTime())
      const available = left === null || left > 0
      return {
        ...entry,
        formatLabel: FORMAT_SHORT[entry.format] ?? entry.format.toUpperCase(),
        meta: [formatBytes(entry.size), formatTime(new Date(entry.finishedAt))].filter(Boolean).join(' · '),
        available,
        stateText: left === null ? '' : available ? `Vence en ${left} min` : 'Ya venció',
        href: available ? fileUrl({ download_url: `/jobs/${entry.id}/file` }) : null,
      }
    }),
  )

  function convertAgain(entryUrl: string) {
    conversion.reset()
    source.value = 'enlace'
    text.value = entryUrl
  }

  // --- Retomar al recargar ---------------------------------------------------
  const saved = readSaved<SavedContext>()
  if (saved) {
    restoring = true
    const ctx = saved.context
    conversion.resume(saved.id, ctx)
    if (ctx?.url) {
      text.value = ctx.url
      const stopWatching = watch([info, infoError], ([value, err]) => {
        if (value) {
          format.value = ctx.format
          quality.value = ctx.quality
          part.value = ctx.part
          startText.value = ctx.startText
          endText.value = ctx.endText
        }
        if (value || err) {
          stopWatching()
          nextTick(() => (restoring = false))
        }
      })
    } else {
      nextTick(() => (restoring = false))
    }
  }

  return {
    source,
    text,
    file,
    chooseFile,
    info,
    loading,
    infoError,
    localUrl,
    canPaste,
    paste,
    pasteError,
    tryExample,
    format,
    isAudio,
    quality,
    qualityOptions,
    qualityNote,
    part,
    partOptions,
    chapters,
    chapterIndex,
    selectChapter,
    startText,
    endText,
    clip,
    clipError,
    clipLengthText,
    clipRange,
    setClipStart,
    setClipEnd,
    trimmed,
    maxMinutes,
    startOffer,
    startOfferText,
    acceptStartOffer,
    dismissStartOffer,
    tagTitle,
    tagArtist,
    onlyMusic,
    normalize,
    fade,
    splitChapters,
    canEditTags,
    canOnlyMusic,
    canSplitChapters,
    canNormalize,
    canFade,
    hasInfo,
    finished,
    blockedReason,
    canConvert,
    steps,
    job: conversion.job,
    jobError: conversion.error,
    connectionLost: conversion.lost,
    retryPolling: conversion.retryPolling,
    busy: conversion.busy,
    uploading: computed(() => conversion.uploadProgress.value !== null),
    percent,
    percentKnown,
    stageText,
    result,
    history,
    convertAgain,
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

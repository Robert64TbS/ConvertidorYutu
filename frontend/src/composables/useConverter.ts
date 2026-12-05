import { computed, inject, provide, reactive, ref, watch, type InjectionKey } from 'vue'
import type { OutputFormat } from '../api/jobs'
import { useConversion } from './useConversion'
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

  // Si cambian el enlace o las opciones, el resultado anterior ya no aplica
  watch([text, format, quality], () => {
    if (!conversion.busy.value) conversion.reset()
  })

  const hasInfo = computed(() => info.value !== null)
  const jobActive = computed(() => conversion.job.value !== null || conversion.busy.value)
  const finished = computed(() => conversion.job.value?.status === 'finished')

  const blockedReason = computed(() => {
    if (!info.value) return 'Primero pega el enlace de un video en el paso 1.'
    if (info.value.too_long) return 'Este video es demasiado largo para convertirlo.'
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
    if (url.value && canConvert.value) conversion.start(url.value, format.value, quality.value)
  }

  function startOver() {
    conversion.reset()
    text.value = ''
    format.value = 'mp3'
  }

  return {
    text,
    info,
    loading,
    infoError,
    format,
    quality,
    qualityOptions,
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

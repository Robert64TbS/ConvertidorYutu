import { useTitle } from '@vueuse/core'
import { computed, onBeforeUnmount, ref } from 'vue'
import { ApiError } from '../api/client'
import { createJob, createUpload, getJob, type ConvertOptions, type Job, type JobRequest } from '../api/jobs'
import { retryDelay } from '../utils/backoff'

const POLL_MS = 1500
const BASE_TITLE = 'Convertidor YouTube'
const LOST =
  'Perdimos la conexión con el servidor y no sabemos cómo va tu archivo. Revisa tu internet y toca Intentar de nuevo.'

/** Lo que se guarda en sessionStorage para retomar la conversión si se recarga la página. */
export interface SavedConversion<T = unknown> {
  id: string
  /** Lo que la vista quiera restaurar (enlace y opciones elegidas) */
  context: T
}

export const SESSION_KEY = 'convertidor:conversion'

export function readSaved<T>(): SavedConversion<T> | null {
  try {
    const raw = sessionStorage.getItem(SESSION_KEY)
    return raw ? (JSON.parse(raw) as SavedConversion<T>) : null
  } catch {
    return null
  }
}

function save(value: SavedConversion | null) {
  try {
    if (value) sessionStorage.setItem(SESSION_KEY, JSON.stringify(value))
    else sessionStorage.removeItem(SESSION_KEY)
  } catch {
    // Sin sessionStorage simplemente no se puede retomar
  }
}

/** Crea un trabajo de conversión y consulta su estado hasta que termine. */
export function useConversion() {
  const job = ref<Job | null>(null)
  const error = ref<string | null>(null)
  const starting = ref(false)
  /** Mientras se sube un archivo propio: 0-100 */
  const uploadProgress = ref<number | null>(null)
  let timer: ReturnType<typeof setTimeout> | undefined
  let failures = 0
  let context: unknown = null

  const busy = computed(
    () => starting.value || job.value?.status === 'queued' || job.value?.status === 'started',
  )

  // El título de la pestaña muestra el avance: se puede cambiar de pestaña sin perderlo
  const title = computed(() => {
    if (uploadProgress.value !== null) return `Subiendo ${Math.round(uploadProgress.value)} % · ${BASE_TITLE}`
    const current = job.value
    if (current?.status === 'finished') return `Listo · ${BASE_TITLE}`
    if (current?.status === 'failed') return `Error · ${BASE_TITLE}`
    if (busy.value) {
      if (current?.stage === 'downloading' && current.progress)
        return `${Math.round(current.progress)} % · ${BASE_TITLE}`
      return `Convirtiendo… · ${BASE_TITLE}`
    }
    return BASE_TITLE
  })
  useTitle(title)

  function stop() {
    clearTimeout(timer)
    timer = undefined
  }

  function schedule(id: string, ms = POLL_MS) {
    stop()
    timer = setTimeout(() => poll(id), ms)
  }

  async function poll(id: string) {
    try {
      job.value = await getJob(id)
      failures = 0
      error.value = null
      if (busy.value) schedule(id)
      else if (job.value.status === 'failed') save(null)
    } catch (e) {
      // 404: el trabajo venció o no existe; no tiene sentido seguir preguntando
      if (e instanceof ApiError && e.status === 404) {
        error.value = e.message
        job.value = null
        save(null)
        return
      }
      failures += 1
      const wait = retryDelay(failures)
      if (wait === null) error.value = LOST
      else schedule(id, wait)
    }
  }

  function track(created: Job) {
    job.value = created
    failures = 0
    save({ id: created.id, context })
    if (busy.value) schedule(created.id)
  }

  async function start(payload: JobRequest, ctx: unknown = null) {
    stop()
    error.value = null
    job.value = null
    context = ctx
    starting.value = true
    try {
      track(await createJob(payload))
    } catch (e) {
      error.value = (e as Error).message
    } finally {
      starting.value = false
    }
  }

  async function startUpload(file: File, options: ConvertOptions, ctx: unknown = null) {
    stop()
    error.value = null
    job.value = null
    context = ctx
    starting.value = true
    uploadProgress.value = 0
    try {
      track(await createUpload(file, options, (p) => (uploadProgress.value = p)))
    } catch (e) {
      error.value = (e as Error).message
    } finally {
      starting.value = false
      uploadProgress.value = null
    }
  }

  /** Retoma un trabajo guardado (por ejemplo, tras recargar la página). */
  function resume(id: string, ctx: unknown = null) {
    context = ctx
    failures = 0
    error.value = null
    poll(id)
  }

  /** Vuelve a consultar después de perder la conexión. */
  function retryPolling() {
    if (job.value) resume(job.value.id, context)
  }

  function reset() {
    stop()
    job.value = null
    error.value = null
    save(null)
  }

  onBeforeUnmount(stop)

  return { job, error, busy, uploadProgress, lost: computed(() => error.value === LOST), start, startUpload, resume, retryPolling, reset }
}

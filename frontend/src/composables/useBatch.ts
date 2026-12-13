import { computed, onBeforeUnmount, ref } from 'vue'
import { ApiError } from '../api/client'
import { createBatch, createBatchZip, getBatch, type Batch, type BatchRequest } from '../api/playlists'
import { retryDelay } from '../utils/backoff'
import { summarizeBatch } from '../utils/playlist'

const POLL_MS = 2000
const LOST =
  'Perdimos la conexión con el servidor y no sabemos cómo va tu lista. Revisa tu internet y toca Intentar de nuevo.'

export const BATCH_SESSION_KEY = 'convertidor:lista'

export function readSavedBatch<T>(): { id: string; context: T } | null {
  try {
    const raw = sessionStorage.getItem(BATCH_SESSION_KEY)
    return raw ? (JSON.parse(raw) as { id: string; context: T }) : null
  } catch {
    return null
  }
}

function save(value: { id: string; context: unknown } | null) {
  try {
    if (value) sessionStorage.setItem(BATCH_SESSION_KEY, JSON.stringify(value))
    else sessionStorage.removeItem(BATCH_SESSION_KEY)
  } catch {
    // Sin sessionStorage simplemente no se puede retomar
  }
}

/** Convierte los videos elegidos de una lista y consulta cómo va cada uno. */
export function useBatch() {
  const batch = ref<Batch | null>(null)
  const error = ref<string | null>(null)
  const starting = ref(false)
  const zipStarting = ref(false)
  const zipError = ref<string | null>(null)
  let timer: ReturnType<typeof setTimeout> | undefined
  let failures = 0
  let context: unknown = null

  const summary = computed(() => summarizeBatch(batch.value))
  const zipBusy = computed(() => {
    const zip = batch.value?.zip
    return zipStarting.value || zip?.status === 'queued' || zip?.status === 'started'
  })
  const busy = computed(() => starting.value || (!!batch.value && !summary.value.ended))

  function stop() {
    clearTimeout(timer)
    timer = undefined
  }

  function schedule(id: string, ms = POLL_MS) {
    stop()
    timer = setTimeout(() => poll(id), ms)
  }

  function keepPolling(id: string) {
    if (busy.value || zipBusy.value) schedule(id)
  }

  async function poll(id: string) {
    try {
      batch.value = await getBatch(id)
      failures = 0
      error.value = null
      keepPolling(id)
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) {
        error.value = e.message
        batch.value = null
        save(null)
        return
      }
      failures += 1
      const wait = retryDelay(failures)
      if (wait === null) error.value = LOST
      else schedule(id, wait)
    }
  }

  async function start(payload: BatchRequest, ctx: unknown = null) {
    stop()
    error.value = null
    zipError.value = null
    batch.value = null
    context = ctx
    starting.value = true
    try {
      const created = await createBatch(payload)
      batch.value = created
      failures = 0
      save({ id: created.id, context })
      keepPolling(created.id)
    } catch (e) {
      error.value = (e as Error).message
    } finally {
      starting.value = false
    }
  }

  async function requestZip() {
    const current = batch.value
    if (!current || zipBusy.value) return
    zipError.value = null
    zipStarting.value = true
    try {
      batch.value = await createBatchZip(current.id)
      keepPolling(current.id)
    } catch (e) {
      zipError.value = (e as Error).message
    } finally {
      zipStarting.value = false
    }
  }

  function resume(id: string, ctx: unknown = null) {
    context = ctx
    failures = 0
    error.value = null
    poll(id)
  }

  function retryPolling() {
    if (batch.value) resume(batch.value.id, context)
  }

  function reset() {
    stop()
    batch.value = null
    error.value = null
    zipError.value = null
    save(null)
  }

  onBeforeUnmount(stop)

  return {
    batch,
    summary,
    error,
    zipError,
    busy,
    zipBusy,
    lost: computed(() => error.value === LOST),
    start,
    requestZip,
    resume,
    retryPolling,
    reset,
  }
}

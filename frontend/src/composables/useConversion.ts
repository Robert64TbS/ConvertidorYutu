import { computed, onBeforeUnmount, ref } from 'vue'
import { createJob, getJob, type Job, type OutputFormat } from '../api/jobs'

const POLL_MS = 1500

/** Crea un trabajo de conversión y consulta su estado hasta que termine. */
export function useConversion() {
  const job = ref<Job | null>(null)
  const error = ref<string | null>(null)
  const starting = ref(false)
  let timer: ReturnType<typeof setTimeout> | undefined

  const busy = computed(
    () => starting.value || job.value?.status === 'queued' || job.value?.status === 'started',
  )

  function stop() {
    clearTimeout(timer)
    timer = undefined
  }

  async function poll(id: string) {
    try {
      job.value = await getJob(id)
      if (busy.value) timer = setTimeout(() => poll(id), POLL_MS)
    } catch (e) {
      error.value = (e as Error).message
    }
  }

  async function start(url: string, format: OutputFormat, quality: string | null) {
    stop()
    error.value = null
    job.value = null
    starting.value = true
    try {
      const created = await createJob(url, format, quality)
      job.value = created
      timer = setTimeout(() => poll(created.id), POLL_MS)
    } catch (e) {
      error.value = (e as Error).message
    } finally {
      starting.value = false
    }
  }

  function reset() {
    stop()
    job.value = null
    error.value = null
  }

  onBeforeUnmount(stop)

  return { job, error, busy, start, reset }
}

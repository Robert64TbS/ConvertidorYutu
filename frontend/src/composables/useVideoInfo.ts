import { ref, watch, type Ref } from 'vue'
import { getVideoInfo, type VideoInfo } from '../api/info'
import { normalizeYoutubeUrl } from '../utils/youtube'

const DEBOUNCE_MS = 450

/**
 * Busca la información del video automáticamente cuando cambia el texto del enlace.
 * Con `enabled` en false (por ejemplo, mientras se muestra una lista) no busca nada.
 */
export function useVideoInfo(text: Ref<string>, enabled: Ref<boolean> = ref(true)) {
  const info = ref<VideoInfo | null>(null)
  const url = ref<string | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  let timer: ReturnType<typeof setTimeout> | undefined
  let controller: AbortController | undefined

  async function load(target: string) {
    controller?.abort()
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null
    info.value = null
    try {
      info.value = await getVideoInfo(target, current.signal)
      url.value = target
    } catch (e) {
      if (current.signal.aborted) return
      error.value = (e as Error).message
    } finally {
      if (!current.signal.aborted) loading.value = false
    }
  }

  watch([text, enabled], ([value, on]) => {
    clearTimeout(timer)
    controller?.abort()
    info.value = null
    url.value = null
    error.value = null
    loading.value = false

    if (!on || !value.trim()) return

    const normalized = normalizeYoutubeUrl(value)
    timer = setTimeout(() => {
      if (normalized) {
        load(normalized)
      } else {
        error.value = 'Este enlace no es de YouTube. Revisa que lo copiaste completo.'
      }
    }, DEBOUNCE_MS)
  })

  return { info, url, loading, error }
}

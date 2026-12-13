import { computed, ref, watch, type Ref } from 'vue'
import { getLimits, type VideoInfo } from '../api/info'
import { getPlaylist, type Playlist } from '../api/playlists'
import { selectableIds, toggleId, unavailableReason } from '../utils/playlist'
import { formatDuration, playlistIdFrom, videoIdFrom } from '../utils/youtube'

const DEBOUNCE_MS = 450

/**
 * Lista de reproducción del enlace pegado: la carga, arma la selección y entrega una
 * VideoInfo "de lista" para que formato y calidad funcionen igual que con un video.
 *
 * - Enlace de lista (playlist?list=…): se abre la lista.
 * - Enlace de un video que además trae `list=`: se convierte el video y se ofrece la lista.
 */
export function usePlaylist(text: Ref<string>, enabled: Ref<boolean>) {
  const listId = computed(() => playlistIdFrom(text.value))
  const hasVideo = computed(() => videoIdFrom(text.value) !== null)
  // Los Mix de YouTube no se pueden descargar: no se ofrecen
  const isMix = computed(() => !!listId.value?.startsWith('RD'))
  const wantsList = ref(false)

  const active = computed(() => enabled.value && !!listId.value && (wantsList.value || !hasVideo.value))
  const offer = computed(() => enabled.value && !!listId.value && hasVideo.value && !wantsList.value && !isMix.value)
  /** Enlace limpio de la lista (sin el video ni rastreadores) */
  const url = computed(() => (listId.value ? `https://www.youtube.com/playlist?list=${listId.value}` : null))

  const playlist = ref<Playlist | null>(null)
  const info = ref<VideoInfo | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const selected = ref<string[]>([])

  let timer: ReturnType<typeof setTimeout> | undefined
  let controller: AbortController | undefined

  function clear() {
    clearTimeout(timer)
    controller?.abort()
    playlist.value = null
    info.value = null
    error.value = null
    loading.value = false
    selected.value = []
  }

  async function load(target: string) {
    const current = new AbortController()
    controller = current
    loading.value = true
    try {
      const [data, limits] = await Promise.all([getPlaylist(target, current.signal), getLimits()])
      if (current.signal.aborted) return
      playlist.value = data
      // Todo lo que se puede convertir queda marcado; se desmarca lo que no se quiere
      selected.value = selectableIds(data.items)
      const first = data.items.find((item) => item.available)
      info.value = {
        id: data.id,
        title: data.title,
        channel: data.channel,
        duration: null,
        thumbnail: first?.thumbnail ?? null,
        too_long: false,
        max_duration: data.max_duration,
        audio_qualities: limits.audio_qualities,
        video_qualities: limits.video_qualities,
        default_audio_quality: limits.default_audio_quality,
        default_video_quality: limits.default_video_quality,
        chapters: [],
        license: null,
        creative_commons: false,
        has_music_marks: false,
      }
    } catch (e) {
      if (current.signal.aborted) return
      error.value = (e as Error).message
    } finally {
      if (!current.signal.aborted) loading.value = false
    }
  }

  watch(text, () => (wantsList.value = false))

  watch(
    [active, url],
    ([isActive, target]) => {
      clear()
      if (!isActive || !target) return
      loading.value = true
      timer = setTimeout(() => load(target), DEBOUNCE_MS)
    },
    { immediate: true },
  )

  const order = computed(() => playlist.value?.items.map((item) => item.id) ?? [])
  const selectable = computed(() => selectableIds(playlist.value?.items ?? []))
  const allSelected = computed(
    () => selectable.value.length > 0 && selectable.value.every((id) => selected.value.includes(id)),
  )
  const maxMinutes = computed(() => Math.floor((playlist.value?.max_duration ?? 0) / 60))

  const items = computed(() =>
    (playlist.value?.items ?? []).map((item, index) => ({
      ...item,
      number: index + 1,
      durationText: formatDuration(item.duration),
      reason: unavailableReason(item, maxMinutes.value),
      selected: selected.value.includes(item.id),
    })),
  )

  /** "Mostramos los primeros 25 de 40 videos." */
  const truncatedText = computed(() => {
    const data = playlist.value
    if (!data?.truncated) return null
    return `La lista tiene ${data.total} videos. Mostramos los primeros ${data.max_items}: es lo máximo que se puede convertir de una vez.`
  })

  function toggle(id: string) {
    if (!selectable.value.includes(id)) return
    selected.value = toggleId(selected.value, id, order.value)
  }

  function toggleAll() {
    selected.value = allSelected.value ? [] : [...selectable.value]
  }

  return {
    listId,
    url,
    active,
    offer,
    playlist,
    info,
    loading,
    error,
    items,
    selected,
    selectedCount: computed(() => selected.value.length),
    selectableCount: computed(() => selectable.value.length),
    allSelected,
    truncatedText,
    toggle,
    toggleAll,
    showList: () => (wantsList.value = true),
    onlyVideo: () => (wantsList.value = false),
    /** Se abrió desde el enlace de un video: se puede volver a ese video */
    cameFromVideo: hasVideo,
  }
}

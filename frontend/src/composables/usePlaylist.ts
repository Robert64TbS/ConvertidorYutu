import { computed, ref, watch, type Ref } from 'vue'
import { getLimits, type VideoInfo } from '../api/info'
import { getPlaylist, type Playlist } from '../api/playlists'
import {
  firstIds,
  selectAllLabel,
  selectableIds,
  selectionCountText,
  selectionLimit,
  toggleId,
  unavailableReason,
} from '../utils/playlist'
import { formatDuration, isMixList, MIX_NOTICE, playlistIdFrom, videoIdFrom } from '../utils/youtube'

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
  const isMix = computed(() => isMixList(listId.value))
  const wantsList = ref(false)

  const active = computed(() => enabled.value && !!listId.value && (wantsList.value || !hasVideo.value))
  const offer = computed(() => enabled.value && !!listId.value && hasVideo.value && !wantsList.value && !isMix.value)
  /** Video que viene de un Mix: se convierte solo el video y se explica por qué */
  const mixNotice = computed(() => (enabled.value && isMix.value && hasVideo.value ? MIX_NOTICE : null))
  /** Enlace limpio de la lista (sin el video ni rastreadores) */
  const url = computed(() => (listId.value ? `https://www.youtube.com/playlist?list=${listId.value}` : null))

  const playlist = ref<Playlist | null>(null)
  const info = ref<VideoInfo | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const selected = ref<string[]>([])
  /** Aviso al intentar marcar uno más de los permitidos */
  const limitNotice = ref<string | null>(null)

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
    limitNotice.value = null
  }

  async function load(target: string) {
    const current = new AbortController()
    controller = current
    loading.value = true
    try {
      const [data, limits] = await Promise.all([getPlaylist(target, current.signal), getLimits()])
      if (current.signal.aborted) return
      playlist.value = data
      // Se marca todo lo que se puede convertir, hasta el tope por lista; se desmarca lo que no se quiere
      selected.value = firstIds(selectableIds(data.items), data.max_items)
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
  /** Cuántos se pueden marcar y convertir de una vez */
  const maxItems = computed(() => playlist.value?.max_items ?? 0)
  const limit = computed(() => selectionLimit(selectable.value.length, maxItems.value))
  const allSelected = computed(() => limit.value > 0 && selected.value.length >= limit.value)
  /** La lista tiene más videos convertibles de los que caben en un lote */
  const overLimit = computed(() => selectable.value.length > maxItems.value)
  const maxMinutes = computed(() => Math.floor((playlist.value?.max_duration ?? 0) / 60))

  const items = computed(() =>
    (playlist.value?.items ?? []).map((item, index) => ({
      ...item,
      number: index + 1,
      durationText: formatDuration(item.duration),
      reason: unavailableReason(item, maxMinutes.value),
      selected: selected.value.includes(item.id),
      // Se puede marcar, pero ya se llegó al tope: hay que quitar otro primero
      locked: allSelected.value && overLimit.value && !selected.value.includes(item.id),
    })),
  )

  /** "La lista tiene 500 videos. Mostramos los primeros 200." */
  const truncatedText = computed(() => {
    const data = playlist.value
    if (!data?.truncated) return null
    return `La lista tiene ${data.total} videos. Mostramos los primeros ${data.max_listed}.`
  })

  /** Explica el tope cuando la lista tiene más videos de los que se pueden convertir juntos */
  const limitText = computed(() =>
    overLimit.value
      ? `Puedes convertir hasta ${maxItems.value} videos a la vez. Elige cuáles: vienen marcados los primeros ${maxItems.value}.`
      : null,
  )

  function toggle(id: string) {
    if (!selectable.value.includes(id)) return
    const next = toggleId(selected.value, id, order.value, maxItems.value)
    limitNotice.value =
      next === selected.value ? `Ya marcaste ${maxItems.value}, el máximo por lista. Quita uno para marcar otro.` : null
    selected.value = next
  }

  function toggleAll() {
    limitNotice.value = null
    selected.value = allSelected.value ? [] : firstIds(selectable.value, maxItems.value)
  }

  return {
    listId,
    url,
    active,
    offer,
    mixNotice,
    playlist,
    info,
    loading,
    error,
    items,
    selected,
    selectedCount: computed(() => selected.value.length),
    selectableCount: computed(() => selectable.value.length),
    allSelected,
    countText: computed(() => selectionCountText(selected.value.length, selectable.value.length, maxItems.value)),
    selectAllText: computed(() => selectAllLabel(selected.value.length, selectable.value.length, maxItems.value)),
    truncatedText,
    limitText,
    limitNotice,
    toggle,
    toggleAll,
    showList: () => (wantsList.value = true),
    onlyVideo: () => (wantsList.value = false),
    /** Se abrió desde el enlace de un video: se puede volver a ese video */
    cameFromVideo: hasVideo,
  }
}

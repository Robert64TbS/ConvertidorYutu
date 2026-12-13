import { computed, onBeforeUnmount, onMounted, ref, watch, type Ref } from 'vue'
import { zoomWindow } from '../utils/clip'
import { createMediaPlayer } from '../utils/mediaPlayer'
import { formatClock } from '../utils/youtube'
import { loadYoutubeApi, YT_EMBED_BLOCKED, YT_PLAYING, type YTPlayer } from '../utils/youtubePlayer'
import { useConverterState } from './useConverter'

const TICK_MS = 250

/**
 * Reproductor para elegir la parte del video (de YouTube o un archivo propio). Lo usan las dos skins:
 * cada una pone su propio aspecto y le pasa el elemento donde va el video.
 * Lee y escribe el tramo en useConverter (los campos Desde/Hasta se actualizan solos).
 */
export function useClipPlayer(container: Ref<HTMLElement | undefined>) {
  const c = useConverterState()

  const ready = ref(false)
  const playing = ref(false)
  /** 'bloqueado': quien subió el video no deja verlo fuera de YouTube. 'fallo': no cargó. */
  const problem = ref<'bloqueado' | 'fallo' | null>(null)
  const currentTime = ref(0)

  let player: YTPlayer | null = null
  let timer: ReturnType<typeof setInterval> | undefined
  /** Si se está escuchando la parte elegida, en qué segundo hay que parar */
  let stopAt: number | null = null

  const duration = computed(() => c.info?.duration ?? 0)
  const currentText = computed(() => formatClock(currentTime.value))

  function tick() {
    if (!player) return
    currentTime.value = player.getCurrentTime() || 0
    if (stopAt !== null && currentTime.value >= stopAt) {
      player.pauseVideo()
      stopAt = null
    }
  }

  function onReady() {
    ready.value = true
    clearInterval(timer)
    timer = setInterval(tick, TICK_MS)
  }

  async function create() {
    if (!container.value) return
    // Archivo propio: reproductor nativo del navegador, sin YouTube
    if (c.source === 'archivo') {
      if (!c.localUrl) return
      player = createMediaPlayer(container.value, c.localUrl, {
        onReady,
        onPlayingChange: (value) => {
          playing.value = value
          tick()
        },
        onError: () => (problem.value = 'fallo'),
      })
      return
    }
    const id = c.info?.id
    if (!id) return
    try {
      const YT = await loadYoutubeApi()
      if (!container.value) return // se cerró mientras cargaba
      // YouTube reemplaza el elemento por un iframe: le damos uno propio, no el de Vue
      const target = document.createElement('div')
      container.value.replaceChildren(target)
      player = new YT.Player(target, {
        // Sin cookies de YouTube hasta que se reproduce
        host: 'https://www.youtube-nocookie.com',
        videoId: id,
        width: '100%',
        height: '100%',
        playerVars: { rel: 0, playsinline: 1, modestbranding: 1 },
        events: {
          onReady,
          onStateChange: (e) => {
            playing.value = e.data === YT_PLAYING
            tick()
          },
          onError: (e) => {
            problem.value = YT_EMBED_BLOCKED.has(e.data) ? 'bloqueado' : 'fallo'
          },
        },
      })
    } catch {
      problem.value = 'fallo'
    }
  }

  function destroy() {
    clearInterval(timer)
    player?.destroy()
    player = null
    ready.value = false
    playing.value = false
    stopAt = null
  }

  onMounted(create)
  onBeforeUnmount(destroy)

  // Otro video: empezamos de nuevo
  watch(
    () => c.info?.id,
    (id, old) => {
      if (!id || id === old || !player || c.source === 'archivo') return
      problem.value = null
      currentTime.value = 0
      player.cueVideoById(id)
    },
  )

  // Otro archivo propio (o se pasó de enlace a archivo): se arma el reproductor de nuevo
  watch(
    () => [c.source, c.localUrl] as const,
    ([source, url], [oldSource]) => {
      if (source === 'archivo' ? !url : oldSource !== 'archivo') return
      destroy()
      problem.value = null
      currentTime.value = 0
      create()
    },
  )

  // --- Acercar la barra: un margen de 30 s alrededor del tramo, fijo mientras se arrastra ---
  const zoomed = ref(false)
  const zoomRange = ref<[number, number]>([0, 0])
  const canZoom = computed(() => duration.value > 120)

  function toggleZoom() {
    if (zoomed.value) {
      zoomed.value = false
      return
    }
    zoomRange.value = zoomWindow(c.clipRange[0], c.clipRange[1], duration.value)
    zoomed.value = true
  }

  /** Límites que usa la barra (todo el video, o la ventana acercada) */
  const sliderMin = computed(() => (zoomed.value ? zoomRange.value[0] : 0))
  const sliderMax = computed(() => (zoomed.value ? zoomRange.value[1] : duration.value || 1))

  function seek(seconds: number) {
    stopAt = null
    currentTime.value = seconds
    player?.seekTo(seconds, true)
  }

  function togglePlay() {
    if (!player) return
    stopAt = null
    if (playing.value) player.pauseVideo()
    else player.playVideo()
  }

  /** "Empezar aquí": el inicio pasa a ser el momento actual */
  function markStart() {
    const t = Math.floor(currentTime.value)
    c.setClipStart(t)
    // Si el final quedaba antes, lo llevamos al final del video
    if (c.clipRange[1] <= t) c.setClipEnd(duration.value)
  }

  /** "Terminar aquí": el final pasa a ser el momento actual */
  function markEnd() {
    c.setClipEnd(Math.ceil(currentTime.value))
  }

  /** Reproduce solo la parte elegida, para confirmarla antes de convertir */
  function playClip() {
    if (!player || !c.clip) return
    player.seekTo(c.clip.start, true)
    player.playVideo()
    stopAt = c.clip.end
  }

  /** Para la barra de dos agarraderas: al mover una, el video salta a ese punto */
  const range = computed<number[]>({
    get: () => [...c.clipRange],
    set: ([start = 0, end = 0]) => {
      const [oldStart, oldEnd] = c.clipRange
      if (start !== oldStart) {
        c.setClipStart(start)
        seek(start)
      } else if (end !== oldEnd) {
        c.setClipEnd(end)
        seek(end)
      }
    },
  })

  return {
    zoomed,
    canZoom,
    toggleZoom,
    sliderMin,
    sliderMax,
    ready,
    playing,
    problem,
    currentTime,
    currentText,
    duration,
    range,
    seek,
    togglePlay,
    markStart,
    markEnd,
    playClip,
  }
}

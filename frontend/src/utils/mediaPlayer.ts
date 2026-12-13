import type { YTPlayer } from './youtubePlayer'

/**
 * Reproductor para un archivo propio, con la misma forma que el de YouTube.
 * Así useClipPlayer (barra, "Empezar aquí", "Escuchar mi parte") funciona igual con los dos.
 */
export function createMediaPlayer(
  container: HTMLElement,
  src: string,
  events: { onReady: () => void; onPlayingChange: (playing: boolean) => void; onError: () => void },
): YTPlayer {
  const el = document.createElement('video')
  el.src = src
  el.controls = true
  el.playsInline = true
  el.preload = 'metadata'
  el.className = 'size-full bg-black object-contain'
  el.addEventListener('loadedmetadata', events.onReady, { once: true })
  el.addEventListener('play', () => events.onPlayingChange(true))
  el.addEventListener('pause', () => events.onPlayingChange(false))
  el.addEventListener('error', events.onError)
  container.replaceChildren(el)

  return {
    playVideo: () => void el.play().catch(() => undefined),
    pauseVideo: () => el.pause(),
    seekTo: (seconds) => {
      el.currentTime = seconds
    },
    cueVideoById: () => undefined,
    getCurrentTime: () => el.currentTime,
    getPlayerState: () => (el.paused ? 2 : 1),
    destroy: () => {
      el.pause()
      el.removeAttribute('src')
      el.load()
      el.remove()
    },
  }
}

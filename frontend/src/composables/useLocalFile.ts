import { onBeforeUnmount, ref, watch, type Ref } from 'vue'
import { getLimits, type VideoInfo } from '../api/info'

/** Extensiones que acepta el servidor (ver backend/app/services/media.py) */
export const ACCEPTED_FILES = '.mp3,.m4a,.aac,.wav,.flac,.ogg,.opus,.mp4,.m4v,.mov,.mkv,.webm,audio/*,video/*'

const VIDEO_HEIGHTS = ['360', '480', '720', '1080']

/** Duración y alto del video leídos por el navegador, sin subir nada todavía. */
function readMedia(url: string): Promise<{ duration: number; height: number | null }> {
  return new Promise((resolve, reject) => {
    const el = document.createElement('video')
    el.preload = 'metadata'
    el.muted = true
    el.onloadedmetadata = () => {
      const duration = Number.isFinite(el.duration) ? el.duration : 0
      resolve({ duration, height: el.videoHeight || null })
      el.removeAttribute('src')
      el.load()
    }
    el.onerror = () => reject(new Error('No pudimos leer tu archivo. Revisa que sea un audio o video válido.'))
    el.src = url
  })
}

/**
 * "Sube tu archivo": arma una VideoInfo a partir del archivo elegido, para que el resto del
 * convertidor (calidades, recorte, reproductor) funcione igual que con un enlace.
 */
export function useLocalFile(file: Ref<File | null>) {
  const info = ref<VideoInfo | null>(null)
  const objectUrl = ref<string | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  let current = 0

  function release() {
    if (objectUrl.value) URL.revokeObjectURL(objectUrl.value)
    objectUrl.value = null
  }

  watch(file, async (value) => {
    const ticket = ++current
    release()
    info.value = null
    error.value = null
    if (!value) {
      loading.value = false
      return
    }
    loading.value = true
    try {
      const limits = await getLimits()
      if (value.size > limits.max_upload_mb * 1024 * 1024)
        throw new Error(`Tu archivo pesa más de ${limits.max_upload_mb} MB. Elige uno más liviano o recórtalo antes.`)
      const url = URL.createObjectURL(value)
      const media = await readMedia(url).catch((e) => {
        URL.revokeObjectURL(url)
        throw e
      })
      if (ticket !== current) return URL.revokeObjectURL(url)
      objectUrl.value = url
      const heights = media.height
        ? VIDEO_HEIGHTS.filter((h) => Number(h) <= Math.max(media.height!, 360))
        : []
      const videoQualities = limits.video_qualities.filter((q) => heights.includes(q.id))
      const defaultVideo =
        videoQualities.filter((q) => Number(q.id) <= Number(limits.default_video_quality)).slice(-1)[0]?.id ??
        videoQualities[0]?.id ??
        null
      info.value = {
        id: 'archivo',
        title: value.name.replace(/\.[^.]+$/, '') || value.name,
        channel: null,
        duration: Math.round(media.duration) || null,
        thumbnail: null,
        too_long: media.duration > limits.max_duration,
        max_duration: limits.max_duration,
        audio_qualities: limits.audio_qualities,
        video_qualities: videoQualities,
        default_audio_quality: limits.default_audio_quality,
        default_video_quality: defaultVideo,
        chapters: [],
        license: null,
        creative_commons: false,
        has_music_marks: false,
      }
    } catch (e) {
      if (ticket === current) error.value = (e as Error).message
    } finally {
      if (ticket === current) loading.value = false
    }
  })

  onBeforeUnmount(release)

  return { info, objectUrl, loading, error }
}

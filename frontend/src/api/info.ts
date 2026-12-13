import { request } from './client'

export interface QualityOption {
  id: string
  label: string
  detail: string
}

export interface Chapter {
  title: string
  start: number
  end: number
}

export interface VideoInfo {
  id: string
  title: string
  channel: string | null
  duration: number | null
  thumbnail: string | null
  too_long: boolean
  max_duration: number
  audio_qualities: QualityOption[]
  video_qualities: QualityOption[]
  default_audio_quality: string
  default_video_quality: string | null
  chapters: Chapter[]
  license: string | null
  /** La licencia permite reutilizar el video */
  creative_commons: boolean
  /** SponsorBlock marcó las partes sin música: se puede ofrecer "Solo la canción" */
  has_music_marks: boolean
}

export function getVideoInfo(url: string, signal?: AbortSignal): Promise<VideoInfo> {
  return request<VideoInfo>(`/info?url=${encodeURIComponent(url)}`, { signal })
}

export interface Limits {
  max_duration: number
  max_upload_mb: number
  file_ttl_minutes: number
  audio_qualities: QualityOption[]
  video_qualities: QualityOption[]
  default_audio_quality: string
  default_video_quality: string
  max_playlist_items: number
}

let limits: Promise<Limits> | null = null

/** Límites del servidor (se piden una sola vez) */
export function getLimits(): Promise<Limits> {
  limits ??= request<Limits>('/limits').catch((e) => {
    limits = null
    throw e
  })
  return limits
}

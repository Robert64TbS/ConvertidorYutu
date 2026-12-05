import { request } from './client'

export interface QualityOption {
  id: string
  label: string
  detail: string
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
}

export function getVideoInfo(url: string, signal?: AbortSignal): Promise<VideoInfo> {
  return request<VideoInfo>(`/info?url=${encodeURIComponent(url)}`, { signal })
}

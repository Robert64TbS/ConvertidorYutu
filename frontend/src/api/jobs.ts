import { apiUrl, request, upload } from './client'

export type OutputFormat = 'mp3' | 'm4a' | 'mp4'
export type JobStatus = 'queued' | 'started' | 'finished' | 'failed'
export type JobStage = 'queued' | 'downloading' | 'converting' | 'finished' | 'failed'

export interface Job {
  id: string
  status: JobStatus
  stage: JobStage
  progress: number | null
  title: string | null
  error: string | null
  download_url: string | null
  file_name: string | null
  file_size: number | null
  /** Fecha ISO en que se borra el archivo */
  expires_at: string | null
}

/** Opciones que valen tanto para un enlace como para un archivo propio */
export interface ConvertOptions {
  format: OutputFormat
  quality: string | null
  /** Recorte opcional, en segundos. Sin ellos se convierte el video completo. */
  start?: number | null
  end?: number | null
  title?: string | null
  artist?: string | null
  /** Quitar intros y charlas sin música (solo audio, video completo) */
  only_music?: boolean
  /** Volumen parejo (solo MP3) */
  normalize?: boolean
  /** Entrada y salida suaves (solo MP3 con recorte) */
  fade?: boolean
  /** Un archivo por capítulo, en un ZIP (solo audio, video completo) */
  split_chapters?: boolean
}

export interface JobRequest extends ConvertOptions {
  url: string
}

export function createJob(payload: JobRequest): Promise<Job> {
  return request<Job>('/jobs', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

/** Sube un archivo propio y lo pone en cola. `onProgress` recibe 0-100 mientras se sube. */
export function createUpload(file: File, options: ConvertOptions, onProgress?: (percent: number) => void) {
  const form = new FormData()
  form.append('file', file)
  for (const [key, value] of Object.entries(options)) {
    if (value === null || value === undefined || value === false || key === 'only_music' || key === 'split_chapters')
      continue
    form.append(key, String(value))
  }
  return upload<Job>('/uploads', form, onProgress)
}

export function getJob(id: string): Promise<Job> {
  return request<Job>(`/jobs/${id}`)
}

export function fileUrl(job: Pick<Job, 'download_url'>): string | null {
  return job.download_url ? apiUrl(job.download_url) : null
}

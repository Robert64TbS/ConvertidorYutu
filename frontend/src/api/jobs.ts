export type OutputFormat = 'mp3' | 'mp4'
export type JobStatus = 'queued' | 'started' | 'finished' | 'failed'

export interface Job {
  id: string
  status: JobStatus
  progress: number | null
  title: string | null
  error: string | null
  download_url: string | null
}

const BASE = '/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    const detail = typeof body?.detail === 'string' ? body.detail : 'Error inesperado del servidor.'
    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

export function createJob(url: string, format: OutputFormat): Promise<Job> {
  return request<Job>('/jobs', {
    method: 'POST',
    body: JSON.stringify({ url, format }),
  })
}

export function getJob(id: string): Promise<Job> {
  return request<Job>(`/jobs/${id}`)
}

export function fileUrl(job: Job): string | null {
  return job.download_url ? `${BASE}${job.download_url}` : null
}

import { apiUrl, request } from './client'

export type OutputFormat = 'mp3' | 'mp4'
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
}

export function createJob(url: string, format: OutputFormat, quality: string | null): Promise<Job> {
  return request<Job>('/jobs', {
    method: 'POST',
    body: JSON.stringify({ url, format, quality }),
  })
}

export function getJob(id: string): Promise<Job> {
  return request<Job>(`/jobs/${id}`)
}

export function fileUrl(job: Job): string | null {
  return job.download_url ? apiUrl(job.download_url) : null
}

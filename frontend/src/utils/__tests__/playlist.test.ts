import { describe, expect, it } from 'vitest'
import type { Job } from '../../api/jobs'
import type { Batch, PlaylistItem } from '../../api/playlists'
import { itemPercent, itemState, selectableIds, summarizeBatch, toggleId, unavailableReason } from '../playlist'

const item = (id: string, extra: Partial<PlaylistItem> = {}): PlaylistItem => ({
  id,
  title: id,
  duration: 200,
  thumbnail: '',
  available: true,
  too_long: false,
  ...extra,
})

const job = (extra: Partial<Job>): Job => ({
  id: 'j',
  status: 'queued',
  stage: 'queued',
  progress: null,
  title: null,
  error: null,
  download_url: null,
  file_name: null,
  file_size: null,
  expires_at: null,
  ...extra,
})

describe('selección de la lista', () => {
  const items = [item('a'), item('b', { available: false }), item('c', { too_long: true }), item('d')]

  it('solo se pueden marcar los disponibles y no muy largos', () => {
    expect(selectableIds(items)).toEqual(['a', 'd'])
  })

  it('marcar y desmarcar conserva el orden de la lista', () => {
    const order = ['a', 'b', 'c', 'd']
    expect(toggleId(['d'], 'a', order)).toEqual(['a', 'd'])
    expect(toggleId(['a', 'd'], 'a', order)).toEqual(['d'])
  })

  it('dice por qué un video no tiene casilla', () => {
    expect(unavailableReason(items[0]!, 30)).toBeNull()
    expect(unavailableReason(items[1]!, 30)).toBe('No disponible')
    expect(unavailableReason(items[2]!, 30)).toBe('Dura más de 30 min')
  })
})

describe('avance del lote', () => {
  it('estado de cada video', () => {
    expect(itemState(null)).toBe('vencido')
    expect(itemState(job({}))).toBe('espera')
    expect(itemState(job({ status: 'started', stage: 'downloading' }))).toBe('descargando')
    expect(itemState(job({ status: 'started', stage: 'converting' }))).toBe('convirtiendo')
    expect(itemState(job({ status: 'finished', stage: 'finished' }))).toBe('listo')
    expect(itemState(job({ status: 'failed', stage: 'failed' }))).toBe('error')
  })

  it('el porcentaje no pasa de 99 hasta terminar', () => {
    expect(itemPercent(job({ status: 'started', stage: 'downloading', progress: 150 }))).toBe(99)
    expect(itemPercent(job({ status: 'finished', stage: 'finished' }))).toBe(100)
    expect(itemPercent(job({ status: 'failed', stage: 'failed' }))).toBe(100)
  })

  it('resume cuántos terminaron y el avance total', () => {
    const batch: Batch = {
      id: 'x',
      title: 'Lista',
      format: 'mp3',
      zip: null,
      items: [
        { video_id: 'a', title: 'A', job: job({ status: 'finished', stage: 'finished' }) },
        { video_id: 'b', title: 'B', job: job({ status: 'started', stage: 'downloading', progress: 50 }) },
      ],
    }
    expect(summarizeBatch(batch)).toEqual({ total: 2, done: 1, failed: 0, ended: false, percent: 75 })

    batch.items[1]!.job = job({ status: 'failed', stage: 'failed' })
    expect(summarizeBatch(batch)).toMatchObject({ done: 1, failed: 1, ended: true, percent: 100 })
    expect(summarizeBatch(null)).toMatchObject({ total: 0, ended: false })
  })
})

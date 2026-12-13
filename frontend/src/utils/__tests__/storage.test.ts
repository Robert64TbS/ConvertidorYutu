import { describe, expect, it } from 'vitest'
import { retryDelay } from '../backoff'
import { addToHistory, HISTORY_KEY, HISTORY_MAX, minutesLeft, readHistory, type HistoryEntry } from '../history'
import { pickQuality, readPrefs, savePrefs } from '../prefs'

/** localStorage de mentira, para probar sin navegador */
function memoryStorage(initial: Record<string, string> = {}) {
  const data = new Map(Object.entries(initial))
  return {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => void data.set(key, value),
  }
}

function entry(id: string): HistoryEntry {
  return {
    id,
    title: `Video ${id}`,
    format: 'mp3',
    fileName: `${id}.mp3`,
    size: 1000,
    expiresAt: null,
    finishedAt: '2026-12-13T10:00:00.000Z',
    url: null,
  }
}

describe('historial', () => {
  it('pone lo último primero, sin repetir y con un máximo', () => {
    const storage = memoryStorage()
    for (let i = 0; i < HISTORY_MAX + 3; i++) addToHistory(storage, entry(String(i)))
    addToHistory(storage, entry('5'))
    const list = readHistory(storage)
    expect(list).toHaveLength(HISTORY_MAX)
    expect(list[0]?.id).toBe('5')
    expect(list.filter((e) => e.id === '5')).toHaveLength(1)
  })

  it('ignora datos dañados', () => {
    expect(readHistory(memoryStorage({ [HISTORY_KEY]: '{no es json' }))).toEqual([])
    expect(readHistory(memoryStorage({ [HISTORY_KEY]: '{"a":1}' }))).toEqual([])
  })

  it('minutesLeft', () => {
    const now = Date.parse('2026-12-13T10:00:00.000Z')
    expect(minutesLeft({ expiresAt: null }, now)).toBeNull()
    expect(minutesLeft({ expiresAt: '2026-12-13T10:20:30.000Z' }, now)).toBe(21)
    expect(minutesLeft({ expiresAt: '2026-12-13T09:00:00.000Z' }, now)).toBe(0)
  })
})

describe('preferencias', () => {
  it('sin nada guardado recomienda MP3', () => {
    expect(readPrefs(memoryStorage())).toEqual({ format: 'mp3', quality: {} })
  })

  it('guarda y lee formato y calidad', () => {
    const storage = memoryStorage()
    savePrefs(storage, { format: 'mp4', quality: { mp4: '720' } })
    expect(readPrefs(storage)).toEqual({ format: 'mp4', quality: { mp4: '720' } })
  })

  it('usa la calidad recordada solo si el video la tiene', () => {
    expect(pickQuality('720', ['360', '720'], '360')).toBe('720')
    expect(pickQuality('1080', ['360', '720'], '720')).toBe('720')
    expect(pickQuality(undefined, ['128'], '128')).toBe('128')
  })
})

describe('reintentos', () => {
  it('espera más cada vez y se rinde después de 3', () => {
    expect([1, 2, 3].map(retryDelay)).toEqual([1500, 3000, 6000])
    expect(retryDelay(4)).toBeNull()
  })
})

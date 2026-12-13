import { describe, expect, it } from 'vitest'
import {
  formatBytes,
  formatClock,
  formatDuration,
  isMixList,
  normalizeYoutubeUrl,
  parseStartParam,
  parseTime,
  playlistIdFrom,
  splitTitle,
  videoIdFrom,
} from '../youtube'

describe('videoIdFrom', () => {
  it.each([
    ['https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'dQw4w9WgXcQ'],
    ['youtu.be/dQw4w9WgXcQ?si=abc', 'dQw4w9WgXcQ'],
    ['https://youtube.com/shorts/dQw4w9WgXcQ', 'dQw4w9WgXcQ'],
    ['https://m.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123', 'dQw4w9WgXcQ'],
    ['https://www.youtube.com/embed/dQw4w9WgXcQ', 'dQw4w9WgXcQ'],
  ])('%s', (text, id) => {
    expect(videoIdFrom(text)).toBe(id)
  })

  it('rechaza otros sitios e IDs mal formados', () => {
    expect(videoIdFrom('https://vimeo.com/123')).toBeNull()
    expect(videoIdFrom('https://www.youtube.com/watch?v=corto')).toBeNull()
    expect(videoIdFrom('')).toBeNull()
  })
})

describe('normalizeYoutubeUrl', () => {
  it('deja solo el video: sin lista, tiempo ni rastreo', () => {
    expect(normalizeYoutubeUrl('youtu.be/dQw4w9WgXcQ?t=95&si=xyz')).toBe(
      'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    )
  })

  it('devuelve null si no es de YouTube', () => {
    expect(normalizeYoutubeUrl('https://example.com/watch?v=dQw4w9WgXcQ')).toBeNull()
  })
})

describe('parseStartParam', () => {
  it.each([
    ['https://youtu.be/dQw4w9WgXcQ?t=95', 95],
    ['https://youtu.be/dQw4w9WgXcQ?t=95s', 95],
    ['https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=1m35s', 95],
    ['https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=1h2m5s', 3725],
    ['https://www.youtube.com/embed/dQw4w9WgXcQ?start=30', 30],
  ])('%s', (text, seconds) => {
    expect(parseStartParam(text)).toBe(seconds)
  })

  it('sin tiempo, en cero o mal escrito devuelve null', () => {
    expect(parseStartParam('https://youtu.be/dQw4w9WgXcQ')).toBeNull()
    expect(parseStartParam('https://youtu.be/dQw4w9WgXcQ?t=0')).toBeNull()
    expect(parseStartParam('https://youtu.be/dQw4w9WgXcQ?t=abc')).toBeNull()
  })
})

describe('parseTime', () => {
  it.each([
    ['1:30', 90],
    ['1:02:05', 3725],
    ['90', 90],
    ['1.30', 90],
    [' 0:05 ', 5],
  ])('%s', (text, seconds) => {
    expect(parseTime(text)).toBe(seconds)
  })

  it('no acepta segundos de 60 o más ni texto', () => {
    expect(parseTime('1:75')).toBeNull()
    expect(parseTime('uno')).toBeNull()
    expect(parseTime('')).toBeNull()
  })
})

describe('formatos de tiempo y tamaño', () => {
  it('formatDuration y formatClock', () => {
    expect(formatDuration(222)).toBe('3:42')
    expect(formatDuration(3725)).toBe('1:02:05')
    expect(formatDuration(null)).toBe('')
    expect(formatClock(0)).toBe('0:00')
    expect(formatClock(65.7)).toBe('1:05')
  })

  it('formatBytes', () => {
    expect(formatBytes(null)).toBe('')
    expect(formatBytes(500)).toBe('1 KB')
    expect(formatBytes(20 * 1024 * 1024)).toBe('20 MB')
  })
})

describe('splitTitle', () => {
  it('separa artista y canción y quita "(Official Video)"', () => {
    expect(splitTitle('Artista - Canción (Official Video)', 'Canal')).toEqual({
      artist: 'Artista',
      title: 'Canción',
    })
  })

  it('sin guion usa el canal, sin " - Topic"', () => {
    expect(splitTitle('Canción [Lyrics]', 'Artista - Topic')).toEqual({ title: 'Canción', artist: 'Artista' })
  })
})

describe('isMixList', () => {
  it('reconoce los Mix de YouTube y nada más', () => {
    const mix = playlistIdFrom('https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=RDdQw4w9WgXcQ&start_radio=1')
    expect(isMixList(mix)).toBe(true)
    expect(isMixList('PLabcdefghij123')).toBe(false)
    expect(isMixList(null)).toBe(false)
  })
})

describe('playlistIdFrom', () => {
  it.each([
    ['https://www.youtube.com/playlist?list=PLabcdefghij123', 'PLabcdefghij123'],
    ['youtube.com/watch?v=dQw4w9WgXcQ&list=PLabcdefghij123&index=2', 'PLabcdefghij123'],
    ['https://music.youtube.com/playlist?list=OLAK5uy_abcdefghijk', 'OLAK5uy_abcdefghijk'],
  ])('%s', (text, id) => {
    expect(playlistIdFrom(text)).toBe(id)
  })

  it.each([
    'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    'https://www.youtube.com/playlist?list=WL',
    'https://example.com/playlist?list=PLabcdefghij123',
    'https://www.youtube.com/playlist?list=PL<script>abc',
  ])('sin lista: %s', (text) => {
    expect(playlistIdFrom(text)).toBeNull()
  })

  it('normalizar el enlace quita la lista (por eso se lee antes)', () => {
    expect(normalizeYoutubeUrl('https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLabcdefghij123')).toBe(
      'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    )
  })
})

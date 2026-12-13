import { describe, expect, it } from 'vitest'
import { choiceSummary, type SummaryInput } from '../summary'

const base: SummaryInput = {
  format: 'mp3',
  quality: { label: 'Alta', detail: '192 kbps' },
  part: 'todo',
  chapterTitle: null,
  clip: null,
  listCount: null,
}

describe('choiceSummary', () => {
  it('resume un audio completo', () => {
    expect(choiceSummary(base)).toEqual(['MP3', 'Alta (192 kbps)', 'Video completo'])
  })

  it('M4A no tiene selector: dice que sale con la calidad original', () => {
    expect(choiceSummary({ ...base, format: 'm4a', quality: null })).toEqual(['M4A', 'Calidad original', 'Video completo'])
  })

  it('una parte muestra desde y hasta', () => {
    const clip = { start: 90, end: 215, length: 125, whole: false }
    expect(choiceSummary({ ...base, part: 'parte', clip })).toContain('De 1:30 a 3:35')
  })

  it('una parte sin tiempos válidos no inventa un tramo', () => {
    expect(choiceSummary({ ...base, part: 'parte' })).toContain('Una parte')
  })

  it('un capítulo usa su nombre', () => {
    expect(choiceSummary({ ...base, part: 'capitulo', chapterTitle: 'Intro' })).toContain('Capítulo: Intro')
    expect(choiceSummary({ ...base, part: 'capitulo' })).toContain('Un capítulo')
  })

  it('una lista dice cuántos videos y no habla de recortes', () => {
    expect(choiceSummary({ ...base, format: 'mp4', quality: { label: 'Alta', detail: '720p' }, listCount: 8 })).toEqual([
      '8 videos',
      'MP4',
      'Alta (720p)',
    ])
    expect(choiceSummary({ ...base, listCount: 1 })[0]).toBe('1 video')
  })
})

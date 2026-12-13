import { describe, expect, it } from 'vitest'
import { resolveClip, zoomWindow } from '../clip'

describe('resolveClip', () => {
  it('acepta un tramo válido', () => {
    expect(resolveClip('0:30', '1:00', 222, 1800)).toEqual({
      clip: { start: 30, end: 60, length: 30, whole: false },
      error: null,
    })
  })

  it('sin final, llega hasta el final del video y marca "todo el video"', () => {
    expect(resolveClip('0:00', '', 222, 1800).clip).toEqual({ start: 0, end: 222, length: 222, whole: true })
  })

  it('explica qué corregir', () => {
    expect(resolveClip('abc', '1:00', 222, 1800).error).toMatch(/inicio/)
    expect(resolveClip('0:10', 'x', 222, 1800).error).toMatch(/final/)
    expect(resolveClip('4:00', '', 222, 1800).error).toMatch(/3:42/)
    expect(resolveClip('0:10', '5:00', 222, 1800).error).toMatch(/3:42/)
    expect(resolveClip('1:00', '1:00', 222, 1800).error).toBe('El final tiene que ir después del inicio.')
  })

  it('respeta el máximo permitido', () => {
    expect(resolveClip('0:00', '40:00', 3600, 1800).error).toMatch(/30 minutos/)
  })
})

describe('zoomWindow', () => {
  it('deja 30 segundos de margen dentro del video', () => {
    expect(zoomWindow(100, 160, 600)).toEqual([70, 190])
    expect(zoomWindow(10, 590, 600)).toEqual([0, 600])
  })
})

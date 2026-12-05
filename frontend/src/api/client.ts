/** Única capa que llama a fetch. Todo pasa por /api (proxy de Vite hacia FastAPI). */

const BASE = '/api'

export class ApiError extends Error {}

export function apiUrl(path: string): string {
  return `${BASE}${path}`
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(apiUrl(path), {
      headers: { 'Content-Type': 'application/json' },
      ...init,
    })
  } catch (e) {
    if ((e as Error).name === 'AbortError') throw e
    throw new ApiError('No pudimos conectar con el servidor. Revisa tu conexión e inténtalo de nuevo.')
  }

  if (!response.ok) {
    const body = await response.json().catch(() => null)
    const detail =
      typeof body?.detail === 'string' ? body.detail : 'Algo salió mal. Inténtalo de nuevo en un momento.'
    throw new ApiError(detail)
  }
  return response.json() as Promise<T>
}

/** Única capa que llama a la API. Todo pasa por /api (proxy de Vite hacia FastAPI). */

const BASE = '/api'

const NO_CONNECTION = 'No pudimos conectar con el servidor. Revisa tu conexión e inténtalo de nuevo.'
const GENERIC = 'Algo salió mal. Inténtalo de nuevo en un momento.'

export class ApiError extends Error {
  /** Código HTTP, o 0 si no hubo respuesta (sin conexión) */
  readonly status: number

  constructor(message: string, status = 0) {
    super(message)
    this.status = status
  }
}

export function apiUrl(path: string): string {
  return `${BASE}${path}`
}

function detailOf(body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail
  return typeof detail === 'string' ? detail : GENERIC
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
    throw new ApiError(NO_CONNECTION)
  }

  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new ApiError(detailOf(body), response.status)
  }
  return response.json() as Promise<T>
}

/**
 * Envía un formulario con archivo. Usa XMLHttpRequest porque fetch todavía no informa
 * cuánto se lleva subido. `onProgress` recibe 0-100.
 */
export function upload<T>(path: string, form: FormData, onProgress?: (percent: number) => void): Promise<T> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', apiUrl(path))
    xhr.responseType = 'json'
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) onProgress((e.loaded / e.total) * 100)
    }
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) resolve(xhr.response as T)
      else reject(new ApiError(detailOf(xhr.response), xhr.status))
    }
    xhr.onerror = () => reject(new ApiError(NO_CONNECTION))
    xhr.send(form)
  })
}

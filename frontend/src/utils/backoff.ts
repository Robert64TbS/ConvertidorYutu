/** Esperas entre reintentos al consultar el avance: 1,5 s, 3 s y 6 s. */
export const RETRY_DELAYS_MS = [1500, 3000, 6000]

/** Espera antes del reintento número `failures` (1, 2, 3...), o null si ya no hay que reintentar. */
export function retryDelay(failures: number): number | null {
  return RETRY_DELAYS_MS[failures - 1] ?? null
}

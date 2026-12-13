"""Fragmentos (inicio/fin) de un video o de un archivo subido.

No depende de yt-dlp: lo usan tanto las descargas de YouTube como los archivos propios.
"""

Clip = tuple[float, float]


class ClipError(Exception):
    """Error con un mensaje apto para mostrar al usuario."""


def clock(seconds: float) -> str:
    """90 -> "1:30", 3725 -> "1:02:05" (para mensajes y nombres de archivo)."""
    s = int(seconds)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def resolve_clip(
    start: int | None,
    end: int | None,
    duration: int,
    max_duration: int | None = None,
) -> Clip | None:
    """Valida el fragmento pedido contra el video real.

    Devuelve (inicio, fin) en segundos, o None si se convierte el video completo.
    `duration` es 0 cuando no se conoce. Lanza ClipError con mensaje amable.
    """
    if start is None and end is None:
        clip, length = None, duration
    else:
        clip_start = start or 0
        clip_end = float(end) if end is not None else float(duration or "inf")
        if duration:
            if clip_start >= duration:
                raise ClipError(
                    f"El inicio ({clock(clip_start)}) está después del final del video "
                    f"({clock(duration)}). Elige un inicio más temprano."
                )
            clip_end = min(clip_end, duration)
        if clip_end - clip_start < 1:
            raise ClipError("El final del fragmento debe ir después del inicio.")
        whole = clip_start == 0 and duration and clip_end >= duration
        clip = None if whole else (float(clip_start), clip_end)
        length = duration if clip_end == float("inf") else clip_end - clip_start

    if max_duration and length and length > max_duration:
        what = "El fragmento" if clip else "El video"
        fix = "Elige un fragmento más corto." if clip else "Prueba con uno más corto o convierte solo una parte."
        raise ClipError(
            f"{what} dura {int(length) // 60} min y el máximo es {max_duration // 60} min. {fix}"
        )
    return clip


def clip_suffix(start: float | None, end: float | None) -> str:
    """Texto para el nombre del archivo: " (0:05-0:12)", o "" si es el video completo."""
    if start is None and end is None:
        return ""
    return f" ({clock(start or 0)}-{clock(end) if end is not None else 'final'})"

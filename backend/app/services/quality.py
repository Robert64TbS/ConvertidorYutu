"""Calidades disponibles, con nombres en lenguaje simple (ver DESIGN.md)."""

# id -> (etiqueta, detalle técnico)
AUDIO_QUALITIES: dict[str, tuple[str, str]] = {
    "128": ("Normal", "128 kbps"),
    "192": ("Alta", "192 kbps"),
}
# No se ofrece 320 kbps: YouTube guarda el audio en unos 160 kbps, así que subir a 320
# no suena mejor y el archivo pesa el doble.
DEFAULT_AUDIO_QUALITY = "192"

# Alturas en píxeles. No se ofrece más de 1080p para no generar archivos enormes.
VIDEO_QUALITIES: dict[str, tuple[str, str]] = {
    "360": ("Ligera", "360p"),
    "480": ("Normal", "480p"),
    "720": ("Alta", "720p"),
    "1080": ("Máxima", "1080p"),
}
DEFAULT_VIDEO_QUALITY = "720"


def available_video_qualities(heights: set[int]) -> list[str]:
    """Calidades de la lista que el video realmente tiene (o supera)."""
    if not heights:
        return []
    top = max(heights)
    return [q for q in VIDEO_QUALITIES if int(q) <= top]


def pick_default_video_quality(available: list[str]) -> str | None:
    """La calidad por defecto, o la mejor disponible por debajo de ella."""
    if not available:
        return None
    candidates = [q for q in available if int(q) <= int(DEFAULT_VIDEO_QUALITY)]
    return candidates[-1] if candidates else available[0]

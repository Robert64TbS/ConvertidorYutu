"""Envoltorio sobre yt-dlp: validación, información del video, opciones y descarga.

Es el único módulo que importa yt-dlp (ver CLAUDE.md).
"""

from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlparse

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError as YtDlpError
from yt_dlp.utils import download_range_func

from app.services.quality import (
    AUDIO_QUALITIES,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_VIDEO_QUALITY,
    VIDEO_QUALITIES,
    available_video_qualities,
    pick_default_video_quality,
)

ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

GENERIC_ERROR = "No pudimos leer este video. Revisa el enlace e inténtalo de nuevo."

# Fragmentos del mensaje de yt-dlp -> mensaje para el usuario (en minúsculas)
_ERROR_MESSAGES: list[tuple[tuple[str, ...], str]] = [
    (("private video",), "Este video es privado. Prueba con otro enlace."),
    (
        ("confirm your age", "age-restricted", "inappropriate for some users"),
        "Este video tiene restricción de edad y no se puede convertir.",
    ),
    (("members-only", "join this channel"), "Este video es solo para miembros del canal."),
    (
        ("is not available in your country", "not made this video available in your country"),
        "Este video no está disponible en tu país.",
    ),
    (("live event", "premieres in"), "Este video aún no se ha estrenado. Prueba más tarde."),
    (
        ("video unavailable", "has been removed", "account associated with this video has been terminated"),
        "Este video ya no está disponible.",
    ),
    (
        ("certificate verify failed", "unable to download api page", "timed out", "connection"),
        "No pudimos conectar con YouTube. Revisa tu conexión e inténtalo de nuevo.",
    ),
]


class DownloadError(Exception):
    """Error con un mensaje apto para mostrar al usuario."""


def is_youtube_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in ALLOWED_HOSTS


def friendly_error(exc: Exception) -> str:
    message = str(exc).lower()
    for needles, friendly in _ERROR_MESSAGES:
        if any(n in message for n in needles):
            return friendly
    return GENERIC_ERROR


def _base_options() -> dict:
    return {"quiet": True, "no_warnings": True, "noplaylist": True}


def fetch_info(url: str) -> dict:
    """Información cruda de yt-dlp, sin descargar. Lanza DownloadError con mensaje amable."""
    opts = _base_options() | {"extract_flat": "in_playlist"}
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except YtDlpError as exc:
        raise DownloadError(friendly_error(exc)) from exc

    if info.get("_type") == "playlist":
        raise DownloadError(
            "Este enlace es de una lista de reproducción. Abre un solo video y copia su enlace."
        )
    if info.get("is_live") or info.get("live_status") in {"is_live", "is_upcoming"}:
        raise DownloadError("No se pueden convertir transmisiones en vivo.")
    return info


def summarize_info(info: dict, max_duration: int) -> dict:
    """Reduce la información de yt-dlp a lo que necesita la interfaz."""
    heights = {
        f["height"]
        for f in info.get("formats") or []
        if f.get("height") and f.get("vcodec") not in (None, "none")
    }
    video_ids = available_video_qualities(heights)
    duration = info.get("duration")
    return {
        "id": info["id"],
        "title": info.get("title") or info["id"],
        "channel": info.get("channel") or info.get("uploader"),
        "duration": int(duration) if duration else None,
        "thumbnail": info.get("thumbnail"),
        "too_long": bool(duration and duration > max_duration),
        "max_duration": max_duration,
        "audio_qualities": [
            {"id": q, "label": label, "detail": detail}
            for q, (label, detail) in AUDIO_QUALITIES.items()
        ],
        "video_qualities": [
            {"id": q, "label": VIDEO_QUALITIES[q][0], "detail": VIDEO_QUALITIES[q][1]}
            for q in video_ids
        ],
        "default_audio_quality": DEFAULT_AUDIO_QUALITY,
        "default_video_quality": pick_default_video_quality(video_ids),
    }


def get_video_info(url: str, max_duration: int) -> dict:
    return summarize_info(fetch_info(url), max_duration)


Clip = tuple[float, float]


def _clock(seconds: float) -> str:
    """90 -> "1:30", 3725 -> "1:02:05" (para mensajes al usuario)."""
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
    `duration` es 0 cuando YouTube no la informa. Lanza DownloadError con mensaje amable.
    """
    if start is None and end is None:
        clip, length = None, duration
    else:
        clip_start = start or 0
        clip_end = float(end) if end is not None else float(duration or "inf")
        if duration:
            if clip_start >= duration:
                raise DownloadError(
                    f"El inicio ({_clock(clip_start)}) está después del final del video "
                    f"({_clock(duration)}). Elige un inicio más temprano."
                )
            clip_end = min(clip_end, duration)
        if clip_end - clip_start < 1:
            raise DownloadError("El final del fragmento debe ir después del inicio.")
        whole = clip_start == 0 and duration and clip_end >= duration
        clip = None if whole else (float(clip_start), clip_end)
        length = duration if clip_end == float("inf") else clip_end - clip_start

    if max_duration and length and length > max_duration:
        what = "El fragmento" if clip else "El video"
        fix = "Elige un fragmento más corto." if clip else "Prueba con uno más corto o convierte solo una parte."
        raise DownloadError(
            f"{what} dura {int(length) // 60} min y el máximo es {max_duration // 60} min. {fix}"
        )
    return clip


def build_options(
    fmt: str,
    output_dir: Path,
    quality: str | None = None,
    progress_hook: Callable[[dict], None] | None = None,
    postprocessor_hook: Callable[[dict], None] | None = None,
    clip: Clip | None = None,
) -> dict:
    opts = _base_options() | {
        "outtmpl": str(output_dir / "%(id)s.%(ext)s"),
        "progress_hooks": [progress_hook] if progress_hook else [],
        "postprocessor_hooks": [postprocessor_hook] if postprocessor_hook else [],
    }
    if clip:
        # yt-dlp baja solo ese tramo (FFmpeg empieza a leer desde el inicio pedido)
        opts["download_ranges"] = download_range_func(None, [clip])
        if fmt == "mp4":
            # Corte exacto: sin esto el video arranca en el fotograma clave anterior
            opts["force_keyframes_at_cuts"] = True
    if fmt == "mp3":
        bitrate = quality or DEFAULT_AUDIO_QUALITY
        opts |= {
            # Al recortar se prefiere M4A: con WebM/Opus, FFmpeg no logra saltar al inicio
            # leyendo desde la URL y el fragmento empezaría en 0:00.
            "format": "bestaudio[ext=m4a]/bestaudio/best" if clip else "bestaudio/best",
            "writethumbnail": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": bitrate,
                },
                # Portada en JPG: MP3 no admite WebP
                {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
                # Título y artista (canal) en las etiquetas ID3
                {"key": "FFmpegMetadata", "add_metadata": True},
                {"key": "EmbedThumbnail"},
            ],
        }
    elif fmt == "mp4":
        h = int(quality or DEFAULT_VIDEO_QUALITY)
        opts |= {
            "format": (
                f"bv*[height<={h}][ext=mp4]+ba[ext=m4a]/"
                f"b[height<={h}][ext=mp4]/"
                f"bv*[height<={h}]+ba/"
                f"b[height<={h}]/b"
            ),
            "merge_output_format": "mp4",
            "postprocessors": [{"key": "FFmpegMetadata", "add_metadata": True}],
        }
    else:
        raise ValueError(f"Formato no soportado: {fmt}")
    return opts


def download(
    url: str,
    fmt: str,
    output_dir: Path,
    quality: str | None = None,
    progress_hook: Callable[[dict], None] | None = None,
    postprocessor_hook: Callable[[dict], None] | None = None,
    max_duration: int | None = None,
    start: int | None = None,
    end: int | None = None,
) -> dict:
    """Descarga y convierte todo el video o el tramo start-end. Devuelve título y ruta del archivo."""
    info = fetch_info(url)
    clip = resolve_clip(start, end, int(info.get("duration") or 0), max_duration)

    output_dir.mkdir(parents=True, exist_ok=True)
    opts = build_options(fmt, output_dir, quality, progress_hook, postprocessor_hook, clip)
    try:
        with YoutubeDL(opts) as ydl:
            ydl.download([url])
    except YtDlpError as exc:
        raise DownloadError(friendly_error(exc)) from exc

    filepath = output_dir / f"{info['id']}.{fmt}"
    if not filepath.exists():
        raise DownloadError("La conversión terminó pero no encontramos el archivo. Inténtalo de nuevo.")

    return {"title": info.get("title") or info["id"], "filepath": str(filepath)}

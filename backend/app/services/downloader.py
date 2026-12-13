"""Envoltorio sobre yt-dlp: validación, información del video, opciones y descarga.

Es el único módulo que importa yt-dlp (ver CLAUDE.md).
"""

import json
import logging
import re
from collections.abc import Callable
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError as YtDlpError
from yt_dlp.utils import download_range_func

from app.services import clips
from app.services.clips import Clip
from app.services.quality import (
    AUDIO_QUALITIES,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_VIDEO_QUALITY,
    VIDEO_QUALITIES,
    available_video_qualities,
    pick_default_video_quality,
)

log = logging.getLogger(__name__)

ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}

GENERIC_ERROR = "No pudimos leer este video. Revisa el enlace e inténtalo de nuevo."
NETWORK_ERROR = "No pudimos conectar con YouTube. Revisa tu conexión e inténtalo de nuevo."

_NETWORK_NEEDLES = ("certificate verify failed", "unable to download api page", "timed out", "connection")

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
    (_NETWORK_NEEDLES, NETWORK_ERROR),
]

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
# Rutas de youtube.com que llevan el ID en el segundo segmento
_ID_PATHS = {"shorts", "embed", "live", "v"}


class DownloadError(Exception):
    """Error con un mensaje apto para mostrar al usuario."""


class NetworkError(DownloadError):
    """Falló la conexión con YouTube: vale la pena reintentar."""


def is_youtube_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in ALLOWED_HOSTS


def video_id(url: str) -> str | None:
    """ID de 11 caracteres del enlace (watch, youtu.be, shorts, embed, live), o None."""
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    parts = [p for p in parsed.path.split("/") if p]
    candidate = None
    if host == "youtu.be":
        candidate = parts[0] if parts else None
    elif parts and parts[0] == "watch":
        candidate = (parse_qs(parsed.query).get("v") or [None])[0]
    elif len(parts) >= 2 and parts[0] in _ID_PATHS:
        candidate = parts[1]
    return candidate if candidate and _ID_RE.match(candidate) else None


def canonical_url(url: str) -> str:
    """Deja solo el video: quita listas, tiempos y rastreadores. Si no hay ID, no se toca."""
    vid = video_id(url)
    return f"https://www.youtube.com/watch?v={vid}" if vid else url


def friendly_error(exc: Exception) -> str:
    message = str(exc).lower()
    for needles, friendly in _ERROR_MESSAGES:
        if any(n in message for n in needles):
            return friendly
    return GENERIC_ERROR


def _to_download_error(exc: Exception) -> DownloadError:
    message = friendly_error(exc)
    cls = NetworkError if message == NETWORK_ERROR else DownloadError
    return cls(message)


def _base_options() -> dict:
    return {"quiet": True, "no_warnings": True, "noplaylist": True}


def _check_info(info: dict) -> dict:
    if info.get("_type") == "playlist":
        raise DownloadError(
            "Este enlace es de una lista de reproducción. Abre un solo video y copia su enlace."
        )
    if info.get("is_live") or info.get("live_status") in {"is_live", "is_upcoming"}:
        raise DownloadError("No se pueden convertir transmisiones en vivo.")
    return info


def _cache_key(url: str) -> str | None:
    vid = video_id(url)
    return f"info:{vid}" if vid else None


def _redis_get(key: str) -> dict | None:
    try:
        from app import queue

        raw = queue.get_redis().get(key)
        return json.loads(raw) if raw else None
    except Exception:  # sin Redis se consulta a YouTube y listo
        log.warning("No se pudo leer la caché de información", exc_info=True)
        return None


def _redis_set(key: str, info: dict) -> None:
    try:
        from app import queue
        from app.config import get_settings

        queue.get_redis().set(key, json.dumps(info), ex=get_settings().info_cache_seconds)
    except Exception:
        log.warning("No se pudo guardar la caché de información", exc_info=True)


def _cache_get(url: str) -> dict | None:
    key = _cache_key(url)
    return _redis_get(key) if key else None


def _cache_set(url: str, info: dict) -> None:
    if key := _cache_key(url):
        _redis_set(key, info)


def fetch_info(url: str, use_cache: bool = True) -> dict:
    """Información cruda de yt-dlp, sin descargar. Lanza DownloadError con mensaje amable.

    Se guarda unos minutos en Redis: la vista previa y la conversión consultan a YouTube
    una sola vez.
    """
    if use_cache and (cached := _cache_get(url)):
        return _check_info(cached)

    opts = _base_options() | {"extract_flat": "in_playlist"}
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            info = ydl.sanitize_info(info, remove_private_keys=True)
    except YtDlpError as exc:
        raise _to_download_error(exc) from exc

    _check_info(info)
    if use_cache:
        _cache_set(url, info)
    return info


def _chapters(info: dict) -> list[dict]:
    result = []
    for ch in info.get("chapters") or []:
        start, end = ch.get("start_time"), ch.get("end_time")
        if start is None or end is None or end - start < 1:
            continue
        result.append({"title": ch.get("title") or f"Capítulo {len(result) + 1}", "start": int(start), "end": int(end)})
    return result


def is_creative_commons(license_text: str | None) -> bool:
    return bool(license_text) and "creative commons" in license_text.lower()


def summarize_info(info: dict, max_duration: int) -> dict:
    """Reduce la información de yt-dlp a lo que necesita la interfaz."""
    heights = {
        f["height"]
        for f in info.get("formats") or []
        if f.get("height") and f.get("vcodec") not in (None, "none")
    }
    video_ids = available_video_qualities(heights)
    duration = info.get("duration")
    license_text = info.get("license")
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
        "chapters": _chapters(info),
        "license": license_text,
        "creative_commons": is_creative_commons(license_text),
    }


def get_video_info(url: str, max_duration: int) -> dict:
    return summarize_info(fetch_info(url), max_duration)


# --- listas de reproducción ----------------------------------------------------

# Los IDs de lista son más largos que los de video; "WL" (Ver más tarde) y "LL" (Me gusta) son
# privados y quedan fuera por la longitud mínima
_LIST_RE = re.compile(r"^[A-Za-z0-9_-]{10,64}$")
NO_LIST = "Este enlace no tiene una lista de reproducción."
MIX_LIST = (
    "Las listas automáticas de YouTube (Mix) cambian cada vez y no se pueden descargar. "
    "Usa una lista creada por alguien."
)
# Así llegan los videos privados o borrados en una lista leída con extract_flat
_UNAVAILABLE_TITLES = {"[private video]", "[deleted video]", "[unavailable video]"}
_UNAVAILABLE = {"private", "needs_auth", "subscriber_only", "premium_only"}
EMPTY_LIST = "No pudimos leer los videos de esta lista. Revisa que sea pública y que tenga videos."
# Lo único que se guarda de cada lista y de cada video: es todo lo que usa summarize_playlist
_LIST_KEYS = ("_type", "id", "title", "channel", "uploader", "playlist_count")
_ENTRY_KEYS = ("id", "title", "duration", "availability", "live_status")


def playlist_id(url: str) -> str | None:
    """ID de la lista (`list=`) de un enlace de YouTube, o None. Hay que leerlo antes de
    canonical_url, que lo quita."""
    parsed = urlparse(url)
    if (parsed.hostname or "").lower() not in ALLOWED_HOSTS:
        return None
    candidate = (parse_qs(parsed.query).get("list") or [None])[0]
    return candidate if candidate and _LIST_RE.match(candidate) else None


def is_mix(list_id: str) -> bool:
    return list_id.startswith("RD")


def playlist_url(list_id: str) -> str:
    return f"https://www.youtube.com/playlist?list={list_id}"


def fetch_playlist(list_id: str, max_listed: int) -> dict:
    """Lista cruda de yt-dlp (solo títulos, sin entrar a cada video). Se piden max_listed + 1
    entradas para saber si la lista sigue."""
    # "v2": las entradas guardadas con la versión anterior venían vacías
    key = f"playlist:v2:{list_id}:{max_listed}"
    if cached := _redis_get(key):
        return cached

    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "playlistend": max_listed + 1}
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(playlist_url(list_id), download=False)
    except YtDlpError as exc:
        raise _to_download_error(exc) from exc

    if not info or info.get("_type") != "playlist":
        raise DownloadError(NO_LIST)
    # No se usa sanitize_info(remove_private_keys=True): borra `entries` y la lista quedaba sin videos
    info = _slim_playlist(info)
    _redis_set(key, info)
    return info


def _slim_playlist(info: dict) -> dict:
    """Copia chica y serializable de la lista, con solo los datos que se muestran."""
    slim = {k: info.get(k) for k in _LIST_KEYS}
    slim["entries"] = [
        {k: entry.get(k) for k in _ENTRY_KEYS} for entry in info.get("entries") or [] if isinstance(entry, dict)
    ]
    return slim


def summarize_playlist(info: dict, max_items: int, max_duration: int, max_listed: int | None = None) -> dict:
    """Lo que la interfaz necesita para mostrar la lista con casillas. Se muestran hasta
    max_listed videos; max_items es cuántos se pueden marcar y convertir de una vez."""
    max_listed = max(max_listed or max_items, max_items)
    entries = [e for e in info.get("entries") or [] if isinstance(e, dict)]
    items = []
    for entry in entries[:max_listed]:
        vid = entry.get("id")
        if not isinstance(vid, str) or not _ID_RE.match(vid):
            continue
        title = (entry.get("title") or "").strip()
        duration = entry.get("duration")
        duration = int(duration) if isinstance(duration, (int, float)) else None
        available = (
            bool(title)
            and title.lower() not in _UNAVAILABLE_TITLES
            and entry.get("availability") not in _UNAVAILABLE
            and entry.get("live_status") not in {"is_live", "is_upcoming"}
        )
        items.append(
            {
                "id": vid,
                "title": title or "Video no disponible",
                "duration": duration,
                # Miniatura de tamaño medio del propio YouTube: no depende de lo que traiga la lista
                "thumbnail": f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
                "available": available,
                "too_long": bool(duration and duration > max_duration),
            }
        )
    total = info.get("playlist_count")
    total = total if isinstance(total, int) and total >= len(entries) else len(entries)
    return {
        "id": info.get("id") or "",
        "title": info.get("title") or "Lista de reproducción",
        "channel": info.get("channel") or info.get("uploader"),
        "total": total,
        "truncated": total > max_listed,
        "max_items": max_items,
        "max_listed": max_listed,
        "max_duration": max_duration,
        "items": items,
    }


def get_playlist(list_id: str, max_items: int, max_duration: int, max_listed: int | None = None) -> dict:
    if is_mix(list_id):
        raise DownloadError(MIX_LIST)
    max_listed = max(max_listed or max_items, max_items)
    data = summarize_playlist(fetch_playlist(list_id, max_listed), max_items, max_duration, max_listed)
    if not data["items"]:
        raise DownloadError(EMPTY_LIST)
    return data


def resolve_clip(
    start: int | None,
    end: int | None,
    duration: int,
    max_duration: int | None = None,
) -> Clip | None:
    """Igual que clips.resolve_clip, pero con DownloadError (lo que espera el worker)."""
    try:
        return clips.resolve_clip(start, end, duration, max_duration)
    except clips.ClipError as exc:
        raise DownloadError(str(exc)) from exc


# Volumen parejo; el fundido se agrega cuando hay recorte (se conoce la duración)
LOUDNORM = "loudnorm=I=-14:TP=-1.5:LRA=11"
# Categoría de SponsorBlock con las partes de un videoclip que no son la canción
MUSIC_OFFTOPIC = "music_offtopic"


def audio_filters(normalize: bool, fade: bool, length: float | None) -> list[str]:
    """Filtros de FFmpeg para el MP3: volumen parejo y entrada/salida suaves de 1 s."""
    filters = [LOUDNORM] if normalize else []
    if fade and length and length > 2:
        filters += ["afade=t=in:d=1", f"afade=t=out:st={max(length - 1, 0):.2f}:d=1"]
    return filters


def build_options(
    fmt: str,
    output_dir: Path,
    quality: str | None = None,
    progress_hook: Callable[[dict], None] | None = None,
    postprocessor_hook: Callable[[dict], None] | None = None,
    clip: Clip | None = None,
    *,
    only_music: bool = False,
    normalize: bool = False,
    fade: bool = False,
    split_chapters: bool = False,
    sponsorblock_api: str | None = None,
) -> dict:
    opts = _base_options() | {
        "outtmpl": {
            "default": str(output_dir / "%(id)s.%(ext)s"),
            # Con "un archivo por capítulo" cada parte va a su propia carpeta
            "chapter": str(output_dir / "capitulos" / "%(section_number)02d - %(section_title)s.%(ext)s"),
        },
        "progress_hooks": [progress_hook] if progress_hook else [],
        "postprocessor_hooks": [postprocessor_hook] if postprocessor_hook else [],
    }
    if clip:
        # yt-dlp baja solo ese tramo (FFmpeg empieza a leer desde el inicio pedido)
        opts["download_ranges"] = download_range_func(None, [clip])
        if fmt == "mp4":
            # Corte exacto: sin esto el video arranca en el fotograma clave anterior
            opts["force_keyframes_at_cuts"] = True

    # SponsorBlock va antes de la conversión; el recorte de las partes marcadas, después
    before: list[dict] = []
    after_extract: list[dict] = []
    if only_music:
        sb = {"key": "SponsorBlock", "categories": [MUSIC_OFFTOPIC], "when": "after_filter"}
        if sponsorblock_api:
            sb["api"] = sponsorblock_api
        before.append(sb)
        after_extract.append(
            {"key": "ModifyChapters", "remove_sponsor_segments": [MUSIC_OFFTOPIC], "force_keyframes": False}
        )
    tail: list[dict] = []
    if split_chapters:
        tail.append({"key": "FFmpegSplitChapters", "force_keyframes": False})

    if fmt in ("mp3", "m4a"):
        if fmt == "mp3":
            extract = {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": quality or DEFAULT_AUDIO_QUALITY,
            }
        else:
            # M4A desde AAC se copia tal cual: sin recodificar, más rápido y sin perder calidad
            extract = {"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}
        opts |= {
            # Al recortar se prefiere M4A: con WebM/Opus, FFmpeg no logra saltar al inicio
            # leyendo desde la URL y el fragmento empezaría en 0:00.
            "format": (
                "bestaudio[ext=m4a]/bestaudio/best" if clip or fmt == "m4a" else "bestaudio/best"
            ),
            "writethumbnail": True,
            # yt-dlp ordena por etapa ("when"): SponsorBlock y la portada corren antes de
            # convertir; dentro de la misma etapa se respeta este orden.
            "postprocessors": [
                extract,
                # Portada en JPG: MP3 no admite WebP
                {"key": "FFmpegThumbnailsConvertor", "format": "jpg", "when": "before_dl"},
                *before,
                *after_extract,
                # Título y artista en las etiquetas (los editados por la persona, si hay)
                {"key": "FFmpegMetadata", "add_metadata": True},
                {"key": "EmbedThumbnail"},
                *tail,
            ],
        }
        if fmt == "mp3":
            length = clip[1] - clip[0] if clip and clip[1] != float("inf") else None
            filters = audio_filters(normalize, fade, length)
            if filters:
                opts["postprocessor_args"] = {"extractaudio": ["-af", ",".join(filters)]}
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


def size_guard(max_bytes: int, hook: Callable[[dict], None] | None) -> Callable[[dict], None]:
    """Hook de progreso que corta la descarga si el archivo pesaría más de max_bytes."""
    finished_parts: dict[str, int] = {}

    def guard(d: dict) -> None:
        name = d.get("filename") or ""
        total = d.get("total_bytes") or d.get("total_bytes_estimate") or d.get("downloaded_bytes") or 0
        if d.get("status") == "finished":
            finished_parts[name] = int(total)
        current = 0 if d.get("status") == "finished" else int(total)
        if sum(finished_parts.values()) + current > max_bytes:
            raise DownloadError(
                f"Este video pesaría más de {max_bytes // (1024 * 1024)} MB. "
                "Elige una calidad menor o convierte solo una parte."
            )
        if hook:
            hook(d)

    return guard


def _own_error(exc: YtDlpError) -> DownloadError | None:
    """El límite de tamaño se lanza dentro de un hook y yt-dlp puede envolverlo."""
    inner = exc.exc_info[1] if getattr(exc, "exc_info", None) else None
    return inner if isinstance(inner, DownloadError) else None


def expected_parts(info: dict, fmt: str, clipped: bool) -> int:
    """Cuántas descargas hace yt-dlp: en MP4 suelen ser video y audio por separado."""
    if fmt != "mp4" or clipped:
        return 1  # con recorte, FFmpeg baja las dos partes juntas
    return len(info.get("requested_formats") or []) or 2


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
    *,
    title: str | None = None,
    artist: str | None = None,
    only_music: bool = False,
    normalize: bool = False,
    fade: bool = False,
    split_chapters: bool = False,
    max_filesize_mb: int | None = None,
    sponsorblock_api: str | None = None,
) -> dict:
    """Descarga y convierte todo el video o el tramo start-end.

    Devuelve título, ruta del archivo y su nombre para la descarga.
    """
    info = fetch_info(url)
    clip = resolve_clip(start, end, int(info.get("duration") or 0), max_duration)
    if split_chapters and not _chapters(info):
        raise DownloadError("Este video no tiene capítulos. Desmarca “Un archivo por capítulo”.")

    output_dir.mkdir(parents=True, exist_ok=True)
    hook = size_guard(max_filesize_mb * 1024 * 1024, progress_hook) if max_filesize_mb else progress_hook
    opts = build_options(
        fmt,
        output_dir,
        quality,
        hook,
        postprocessor_hook,
        clip,
        only_music=only_music,
        normalize=normalize,
        fade=fade,
        split_chapters=split_chapters,
        sponsorblock_api=sponsorblock_api,
    )
    # Etiquetas editadas: FFmpegMetadata toma "track" y "artist" antes que título y canal
    if title:
        info["track"] = title
    if artist:
        info["artist"] = artist

    try:
        with YoutubeDL(opts) as ydl:
            try:
                # Reusa la información ya consultada (no se vuelve a preguntar a YouTube)
                ydl.process_ie_result(info, download=True)
            except YtDlpError as exc:
                if _own_error(exc):
                    raise
                # Las URLs guardadas pueden haber vencido: se consulta de nuevo
                log.info("Reintentando con información nueva")
                ydl.download([url])
    except DownloadError:
        raise
    except YtDlpError as exc:
        if own := _own_error(exc):
            raise own from exc
        raise _to_download_error(exc) from exc

    base_title = title or info.get("title") or info["id"]
    display = f"{artist} - {base_title}" if artist else base_title
    suffix = clips.clip_suffix(clip[0], clip[1]) if clip else ""

    if split_chapters:
        parts = sorted((output_dir / "capitulos").glob(f"*.{fmt}"))
        if not parts:
            raise DownloadError("No pudimos separar los capítulos. Inténtalo con el video completo.")
        return {
            "title": base_title,
            "parts": [str(p) for p in parts],
            "file_name": f"{display} (capítulos).zip",
        }

    filepath = output_dir / f"{info['id']}.{fmt}"
    if not filepath.exists():
        raise DownloadError("La conversión terminó pero no encontramos el archivo. Inténtalo de nuevo.")

    return {
        "title": base_title,
        "filepath": str(filepath),
        "file_name": f"{display}{suffix}.{fmt}",
    }

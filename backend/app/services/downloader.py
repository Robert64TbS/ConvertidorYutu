"""Envoltorio sobre yt-dlp: validación de URL, opciones por formato y descarga."""

from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlparse

from yt_dlp import YoutubeDL

ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
}


class DownloadError(Exception):
    """Error con un mensaje apto para mostrar al usuario."""


def is_youtube_url(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in ALLOWED_HOSTS


def build_options(
    fmt: str,
    output_dir: Path,
    progress_hook: Callable[[dict], None] | None = None,
) -> dict:
    opts: dict = {
        "outtmpl": str(output_dir / "%(id)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "progress_hooks": [progress_hook] if progress_hook else [],
    }
    if fmt == "mp3":
        opts |= {
            "format": "bestaudio/best",
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
        }
    elif fmt == "mp4":
        opts |= {
            "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
            "merge_output_format": "mp4",
        }
    else:
        raise ValueError(f"Formato no soportado: {fmt}")
    return opts


def fetch_info(url: str) -> dict:
    with YoutubeDL({"quiet": True, "noplaylist": True, "no_warnings": True}) as ydl:
        return ydl.extract_info(url, download=False)


def download(
    url: str,
    fmt: str,
    output_dir: Path,
    progress_hook: Callable[[dict], None] | None = None,
    max_duration: int | None = None,
) -> dict:
    """Descarga y convierte. Devuelve título y ruta del archivo final."""
    info = fetch_info(url)

    duration = info.get("duration") or 0
    if max_duration and duration > max_duration:
        raise DownloadError(
            f"El video dura {duration // 60} min; el máximo es {max_duration // 60} min."
        )
    if info.get("is_live"):
        raise DownloadError("No se pueden convertir transmisiones en vivo.")

    output_dir.mkdir(parents=True, exist_ok=True)
    with YoutubeDL(build_options(fmt, output_dir, progress_hook)) as ydl:
        ydl.download([url])

    filepath = output_dir / f"{info['id']}.{fmt}"
    if not filepath.exists():
        raise DownloadError("La conversión terminó pero no se encontró el archivo.")

    return {"title": info.get("title") or info["id"], "filepath": str(filepath)}

"""Conversión de archivos propios ("Sube tu archivo") con FFmpeg, sin yt-dlp.

Los comandos se arman como listas de argumentos: nunca pasan por una shell.
"""

import json
import subprocess
from collections.abc import Callable
from pathlib import Path

from app.services.clips import Clip
from app.services.quality import DEFAULT_AUDIO_QUALITY, DEFAULT_VIDEO_QUALITY

# Extensiones que se aceptan al subir (en minúsculas, sin punto)
ALLOWED_EXTENSIONS = {"mp3", "m4a", "aac", "wav", "flac", "ogg", "opus", "mp4", "m4v", "mov", "mkv", "webm"}

LOUDNORM = "loudnorm=I=-14:TP=-1.5:LRA=11"


class MediaError(Exception):
    """Error con un mensaje apto para mostrar al usuario."""


def probe(path: Path) -> dict:
    """Duración (s), altura del video (o None) y códec del audio, leídos con ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_type,codec_name,height",
        "-of", "json",
        str(path),
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True).stdout
        data = json.loads(out)
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError) as exc:
        raise MediaError("No pudimos leer tu archivo. Revisa que sea un audio o video válido.") from exc

    streams = data.get("streams") or []
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    video = next((s for s in streams if s.get("codec_type") == "video" and s.get("height")), None)
    if not audio:
        raise MediaError("Tu archivo no tiene sonido. Elige un archivo con audio.")
    duration = float((data.get("format") or {}).get("duration") or 0)
    return {
        "duration": duration,
        "height": int(video["height"]) if video else None,
        "audio_codec": audio.get("codec_name"),
    }


def build_command(
    source: Path,
    output: Path,
    fmt: str,
    quality: str | None,
    clip: Clip | None,
    media: dict,
    *,
    title: str | None = None,
    artist: str | None = None,
    normalize: bool = False,
    fade: bool = False,
) -> list[str]:
    cmd = ["ffmpeg", "-y", "-nostdin", "-hide_banner", "-loglevel", "error"]
    if clip:
        cmd += ["-ss", f"{clip[0]:.3f}"]
    cmd += ["-i", str(source)]
    length = None
    if clip:
        length = clip[1] - clip[0]
        cmd += ["-t", f"{length:.3f}"]

    if fmt == "mp3":
        filters = [LOUDNORM] if normalize else []
        if fade and length and length > 2:
            filters += ["afade=t=in:d=1", f"afade=t=out:st={length - 1:.2f}:d=1"]
        cmd += ["-vn", "-c:a", "libmp3lame", "-b:a", f"{quality or DEFAULT_AUDIO_QUALITY}k"]
        if filters:
            cmd += ["-af", ",".join(filters)]
    elif fmt == "m4a":
        # Si ya es AAC se copia tal cual; si no, se convierte una sola vez
        codec = ["-c:a", "copy"] if media.get("audio_codec") == "aac" else ["-c:a", "aac", "-b:a", "192k"]
        cmd += ["-vn", *codec]
    elif fmt == "mp4":
        if not media.get("height"):
            raise MediaError("Tu archivo es solo audio. Elige MP3 o M4A.")
        h = min(int(quality or DEFAULT_VIDEO_QUALITY), media["height"])
        cmd += [
            "-vf", f"scale=-2:{h}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
        ]
    else:
        raise ValueError(f"Formato no soportado: {fmt}")

    if title:
        cmd += ["-metadata", f"title={title}"]
    if artist:
        cmd += ["-metadata", f"artist={artist}"]
    cmd += ["-progress", "pipe:1", "-nostats", str(output)]
    return cmd


def run(cmd: list[str], total_seconds: float, on_progress: Callable[[float], None] | None = None) -> None:
    """Ejecuta FFmpeg y reporta el avance (0-100) leyendo -progress."""
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert process.stdout is not None
    for line in process.stdout:
        key, _, value = line.strip().partition("=")
        if key == "out_time_us" and on_progress and total_seconds > 0 and value.isdigit():
            on_progress(min(int(value) / 1_000_000 / total_seconds * 100, 99))
    _, stderr = process.communicate()
    if process.returncode != 0:
        raise MediaError("No pudimos convertir tu archivo. Prueba con otro formato.") from RuntimeError(
            stderr[-500:]
        )

"""Tareas que ejecuta el worker de RQ."""

import logging
import time
import zipfile
from pathlib import Path

from rq import get_current_job
from rq.exceptions import NoSuchJobError
from rq.job import Job

from app import queue
from app.config import get_settings
from app.services import filecache, media
from app.services.clips import ClipError, clip_suffix, resolve_clip
from app.services.downloader import (
    GENERIC_ERROR,
    DownloadError,
    NetworkError,
    download,
    expected_parts,
    fetch_info,
    video_id,
)

log = logging.getLogger(__name__)


class _Progress:
    """Guarda etapa y porcentaje en job.meta (la barra nunca retrocede)."""

    def __init__(self, job, parts: int = 1):
        self.job = job
        self.parts = parts
        self.parts_done = 0

    def update(self, stage: str, progress: float | None = None) -> None:
        self.job.meta["stage"] = stage
        if progress is not None:
            self.job.meta["progress"] = max(self.job.meta.get("progress") or 0, round(progress, 1))
        self.job.save_meta()

    def on_download(self, d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                part = d.get("downloaded_bytes", 0) / total
                overall = (self.parts_done + part) / self.parts * 100
                self.update("downloading", min(overall, 99))
        elif status == "finished":
            self.parts_done = min(self.parts_done + 1, self.parts)

    def on_postprocess(self, d: dict) -> None:
        if d.get("status") == "started":
            self.update("converting", 99)

    def fail(self, message: str) -> None:
        self.job.meta["error"] = message
        self.update("failed")


def _zip(parts: list[str], output_dir: Path) -> Path:
    archive = output_dir / "capitulos.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_STORED) as zf:  # el audio ya va comprimido
        for part in parts:
            zf.write(part, arcname=Path(part).name)
    return archive


def _finish(job, progress: _Progress, result: dict, cache_key: str | None) -> dict:
    settings = get_settings()
    if "parts" in result:
        result["filepath"] = str(_zip(result.pop("parts"), Path(result["filepath_dir"])))
    result.pop("filepath_dir", None)
    result["size"] = Path(result["filepath"]).stat().st_size
    job.meta["title"] = result["title"]
    job.meta["file_name"] = result["file_name"]
    progress.update("finished", 100)
    if cache_key:
        filecache.remember(cache_key, job.id, settings.file_ttl_minutes * 60)
    log.info("Conversión lista", extra={"job_id": job.id, "size": result["size"]})
    return result


def convert(
    url: str,
    fmt: str,
    quality: str | None = None,
    start: int | None = None,
    end: int | None = None,
    options: dict | None = None,
) -> dict:
    job = get_current_job()
    settings = get_settings()
    output_dir = settings.downloads_dir / job.id
    options = options or {}
    log.info("Conversión iniciada", extra={"job_id": job.id, "format": fmt, "options": options})

    progress = _Progress(job)
    progress.update("downloading", 0)

    def attempt() -> dict:
        try:
            # La información ya está en caché por la vista previa: no cuesta otra consulta
            info = fetch_info(url)
            progress.parts = expected_parts(info, fmt, start is not None or end is not None)
        except DownloadError:
            progress.parts = 1
        return download(
            url,
            fmt,
            output_dir,
            quality=quality,
            progress_hook=progress.on_download,
            postprocessor_hook=progress.on_postprocess,
            max_duration=settings.max_duration_seconds,
            start=start,
            end=end,
            max_filesize_mb=settings.max_filesize_mb,
            sponsorblock_api=settings.sponsorblock_api,
            **options,
        )

    try:
        try:
            result = attempt()
        except NetworkError:
            # Solo los cortes de conexión se reintentan, una vez
            log.warning("Falló la conexión; se reintenta", extra={"job_id": job.id})
            progress.update("downloading")
            time.sleep(settings.network_retry_seconds)
            progress.parts_done = 0
            result = attempt()
    except DownloadError as exc:
        progress.fail(str(exc))
        log.info("Conversión fallida", extra={"job_id": job.id, "error": str(exc)})
        raise
    except Exception:
        progress.fail(GENERIC_ERROR)
        log.exception("Error inesperado", extra={"job_id": job.id})
        raise

    if "parts" in result:
        result["filepath_dir"] = str(output_dir)
    vid = video_id(url)
    key = filecache.cache_key(vid, fmt, quality, start, end, options) if vid else None
    return _finish(job, progress, result, key)


def convert_file(
    source_name: str,
    original_name: str,
    fmt: str,
    quality: str | None = None,
    start: int | None = None,
    end: int | None = None,
    options: dict | None = None,
) -> dict:
    """Convierte un archivo que la persona subió (ya guardado en downloads/<job_id>/)."""
    job = get_current_job()
    settings = get_settings()
    output_dir = settings.downloads_dir / job.id
    source = output_dir / source_name
    options = options or {}
    progress = _Progress(job)
    progress.update("converting", 0)

    try:
        info = media.probe(source)
        clip = resolve_clip(start, end, int(info["duration"]), settings.max_duration_seconds)
        output = output_dir / f"resultado.{fmt}"
        cmd = media.build_command(
            source,
            output,
            fmt,
            quality,
            clip,
            info,
            title=options.get("title"),
            artist=options.get("artist"),
            normalize=options.get("normalize", False),
            fade=options.get("fade", False),
        )
        total = (clip[1] - clip[0]) if clip else info["duration"]
        media.run(cmd, total, lambda p: progress.update("converting", p))
    except (media.MediaError, ClipError) as exc:
        progress.fail(str(exc))
        raise
    except Exception:
        progress.fail(GENERIC_ERROR)
        log.exception("Error inesperado", extra={"job_id": job.id})
        raise
    finally:
        source.unlink(missing_ok=True)  # el original no se guarda

    title = options.get("title") or Path(original_name).stem or "archivo"
    artist = options.get("artist")
    display = f"{artist} - {title}" if artist else title
    suffix = clip_suffix(clip[0], clip[1]) if clip else ""
    result = {"title": title, "filepath": str(output), "file_name": f"{display}{suffix}.{fmt}"}
    return _finish(job, progress, result, None)


LIST_EXPIRED = "Los archivos de la lista ya no están disponibles. Vuelve a convertirlos."


def _arcname(index: int, name: str, used: set[str]) -> str:
    """Nombre dentro del ZIP: número de la lista y nombre limpio, sin carpetas ni repetidos."""
    clean = "".join("_" if c in '/\\:*?"<>|' or ord(c) < 32 else c for c in name).strip(" .") or "video"
    candidate = f"{index:02d} - {clean}"[:200]
    stem, dot, ext = candidate.rpartition(".")
    n = 2
    while candidate.lower() in used:
        candidate = f"{stem} ({n}).{ext}" if dot else f"{ext} ({n})"
        n += 1
    used.add(candidate.lower())
    return candidate


def zip_batch(job_ids: list[str], title: str, file_name: str) -> dict:
    """Junta en un ZIP los archivos ya convertidos de una lista. Solo lee archivos dentro de
    DOWNLOADS_DIR; los que vencieron se saltan."""
    job = get_current_job()
    settings = get_settings()
    root = settings.downloads_dir.resolve()
    progress = _Progress(job)
    progress.update("converting", 0)

    files: list[tuple[Path, str]] = []
    for job_id in job_ids:
        try:
            done = Job.fetch(job_id, connection=queue.get_redis())
        except NoSuchJobError:
            continue
        if done.get_status(refresh=True) != "finished":
            continue
        result = done.return_value() or {}
        if not result.get("filepath"):
            continue
        path = Path(result["filepath"]).resolve()
        if root in path.parents and path.is_file():
            files.append((path, result.get("file_name") or path.name))

    if not files:
        progress.fail(LIST_EXPIRED)
        raise DownloadError(LIST_EXPIRED)

    output_dir = settings.downloads_dir / job.id
    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / "lista.zip"
    used: set[str] = set()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_STORED) as zf:  # audio y video ya van comprimidos
        for index, (path, name) in enumerate(files, start=1):
            zf.write(path, arcname=_arcname(index, name, used))
            progress.update("converting", index / len(files) * 99)

    result = {"title": title, "filepath": str(archive), "file_name": file_name, "size": archive.stat().st_size}
    job.meta["title"] = title
    job.meta["file_name"] = file_name
    progress.update("finished", 100)
    log.info("ZIP de la lista listo", extra={"job_id": job.id, "files": len(files), "size": result["size"]})
    return result

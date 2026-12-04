"""Tareas que ejecuta el worker de RQ."""

from rq import get_current_job

from app.config import get_settings
from app.services.downloader import DownloadError, download


def convert(url: str, fmt: str) -> dict:
    job = get_current_job()
    settings = get_settings()
    output_dir = settings.downloads_dir / job.id

    def on_progress(d: dict) -> None:
        if d.get("status") != "downloading":
            return
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            job.meta["progress"] = round(d.get("downloaded_bytes", 0) / total * 100, 1)
            job.save_meta()

    job.meta["progress"] = 0
    job.save_meta()

    try:
        result = download(
            url,
            fmt,
            output_dir,
            progress_hook=on_progress,
            max_duration=settings.max_duration_seconds,
        )
    except DownloadError as exc:
        job.meta["error"] = str(exc)
        job.save_meta()
        raise
    except Exception:
        job.meta["error"] = "No se pudo convertir el video. Revisa el enlace e inténtalo de nuevo."
        job.save_meta()
        raise

    job.meta["progress"] = 100
    job.meta["title"] = result["title"]
    job.save_meta()
    return result

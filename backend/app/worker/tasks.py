"""Tareas que ejecuta el worker de RQ."""

from rq import get_current_job

from app.config import get_settings
from app.services.downloader import GENERIC_ERROR, DownloadError, download


def convert(
    url: str,
    fmt: str,
    quality: str | None = None,
    start: int | None = None,
    end: int | None = None,
) -> dict:
    job = get_current_job()
    settings = get_settings()
    output_dir = settings.downloads_dir / job.id

    # MP4 suele bajar video y audio por separado: cada parte es la mitad del progreso.
    # Con recorte, FFmpeg baja las dos partes juntas en una sola descarga.
    clipped = start is not None or end is not None
    expected_parts = 2 if fmt == "mp4" and not clipped else 1
    state = {"parts_done": 0}

    def update(stage: str, progress: float | None = None) -> None:
        job.meta["stage"] = stage
        if progress is not None:
            # La barra nunca retrocede
            job.meta["progress"] = max(job.meta.get("progress") or 0, round(progress, 1))
        job.save_meta()

    def on_progress(d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                part = d.get("downloaded_bytes", 0) / total
                overall = (state["parts_done"] + part) / expected_parts * 100
                update("downloading", min(overall, 99))
        elif status == "finished":
            state["parts_done"] += 1

    def on_postprocess(d: dict) -> None:
        if d.get("status") == "started":
            update("converting", 99)

    update("downloading", 0)

    try:
        result = download(
            url,
            fmt,
            output_dir,
            quality=quality,
            progress_hook=on_progress,
            postprocessor_hook=on_postprocess,
            max_duration=settings.max_duration_seconds,
            start=start,
            end=end,
        )
    except DownloadError as exc:
        job.meta["error"] = str(exc)
        update("failed")
        raise
    except Exception:
        job.meta["error"] = GENERIC_ERROR
        update("failed")
        raise

    job.meta["title"] = result["title"]
    update("finished", 100)
    return result

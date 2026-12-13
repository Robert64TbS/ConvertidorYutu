from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from rq.exceptions import NoSuchJobError
from rq.job import Job

from app import queue
from app.config import get_settings
from app.schemas import JobCreate, JobRead, JobStage, JobStatus
from app.services import filecache
from app.services.downloader import GENERIC_ERROR, canonical_url, is_youtube_url, video_id
from app.services.limits import active_jobs, client_ip, rate_limit, register_active
from app.worker.tasks import convert

router = APIRouter(prefix="/jobs", tags=["jobs"])

_STATUS_MAP = {
    "queued": JobStatus.queued,
    "deferred": JobStatus.queued,
    "scheduled": JobStatus.queued,
    "started": JobStatus.started,
    "finished": JobStatus.finished,
    "failed": JobStatus.failed,
    "stopped": JobStatus.failed,
    "canceled": JobStatus.failed,
}

EXPIRED = "Este archivo ya no está disponible. Vuelve a convertir el video."
NOT_YOUTUBE = "Este enlace no es de YouTube. Revisa que lo copiaste completo."
BUSY = "Ya tienes conversiones en curso. Espera a que terminen y vuelve a intentarlo."


def _fetch(job_id: str) -> Job:
    try:
        return Job.fetch(job_id, connection=queue.get_redis())
    except NoSuchJobError:
        raise HTTPException(status_code=404, detail=EXPIRED)


def _result_file(job: Job) -> tuple[dict, Path] | None:
    """Resultado y ruta del archivo, si el trabajo terminó y el archivo sigue en su lugar."""
    result = job.return_value() if job.get_status(refresh=True) == "finished" else None
    if not result or not result.get("filepath"):
        return None
    filepath = Path(result["filepath"]).resolve()
    downloads_root = get_settings().downloads_dir.resolve()
    if downloads_root not in filepath.parents or not filepath.exists():
        return None
    return result, filepath


def _expires_at(job: Job) -> datetime | None:
    if not job.ended_at:
        return None
    ended = job.ended_at if job.ended_at.tzinfo else job.ended_at.replace(tzinfo=UTC)
    return ended + timedelta(minutes=get_settings().file_ttl_minutes)


def to_read(job: Job) -> JobRead:
    status = _STATUS_MAP.get(job.get_status(refresh=True), JobStatus.queued)
    error = job.meta.get("error")
    if status is JobStatus.failed and not error:
        error = GENERIC_ERROR
    if status in (JobStatus.finished, JobStatus.failed):
        stage = JobStage(status.value)
    else:
        stage = JobStage(job.meta.get("stage") or "queued")

    finished = status is JobStatus.finished
    result = (job.return_value() or {}) if finished else {}
    return JobRead(
        id=job.id,
        status=status,
        stage=stage,
        progress=job.meta.get("progress"),
        title=job.meta.get("title"),
        error=error,
        download_url=f"/jobs/{job.id}/file" if finished else None,
        file_name=result.get("file_name"),
        file_size=result.get("size"),
        expires_at=_expires_at(job) if finished else None,
    )


def check_capacity(request: Request) -> str:
    """IP del visitante, si todavía puede empezar otra conversión."""
    ip = client_ip(request)
    if len(active_jobs(queue.get_redis(), ip)) >= get_settings().max_active_jobs_per_ip:
        raise HTTPException(status_code=429, detail=BUSY)
    return ip


@router.post(
    "",
    response_model=JobRead,
    status_code=202,
    dependencies=[Depends(rate_limit("jobs", "rate_limit_jobs"))],
)
def create_job(payload: JobCreate, request: Request) -> JobRead:
    if not is_youtube_url(str(payload.url)):
        raise HTTPException(status_code=422, detail=NOT_YOUTUBE)
    url = canonical_url(str(payload.url))
    extras = payload.extras()

    # Mismo video con las mismas opciones y el archivo aún disponible: se reusa
    if vid := video_id(url):
        key = filecache.cache_key(vid, payload.format.value, payload.quality, payload.start, payload.end, extras)
        if cached_id := filecache.lookup(key):
            try:
                cached = Job.fetch(cached_id, connection=queue.get_redis())
            except NoSuchJobError:
                cached = None
            if cached and _result_file(cached):
                return to_read(cached)

    settings = get_settings()
    ip = check_capacity(request)
    ttl = settings.file_ttl_minutes * 60
    job = queue.get_queue().enqueue(
        convert,
        url,
        payload.format.value,
        payload.quality,
        payload.start,
        payload.end,
        options=extras,
        job_timeout=settings.job_timeout_seconds,
        result_ttl=ttl,
        failure_ttl=ttl,
    )
    register_active(queue.get_redis(), ip, job.id, settings.job_timeout_seconds + ttl)
    return to_read(job)


@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: str) -> JobRead:
    return to_read(_fetch(job_id))


def _safe_name(name: str) -> str:
    """Sin barras ni caracteres de control: el navegador lo usa como nombre del archivo."""
    cleaned = "".join("_" if c in '/\\:*?"<>|' or ord(c) < 32 else c for c in name).strip(" .")
    return cleaned[:180] or "archivo"


@router.get("/{job_id}/file")
def download_file(job_id: str) -> FileResponse:
    job = _fetch(job_id)
    if job.get_status(refresh=True) != "finished" or not job.return_value():
        raise HTTPException(status_code=409, detail="El archivo aún no está listo.")

    found = _result_file(job)
    if not found:
        raise HTTPException(status_code=410, detail=EXPIRED)
    result, filepath = found
    name = result.get("file_name") or f"{result['title']}{filepath.suffix}"
    # FileResponse responde a Range: el reproductor puede escuchar antes de descargar
    return FileResponse(filepath, filename=_safe_name(name))

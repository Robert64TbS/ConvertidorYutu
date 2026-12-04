from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from rq.exceptions import NoSuchJobError
from rq.job import Job

from app.config import get_settings
from app.queue import get_queue, get_redis
from app.schemas import JobCreate, JobRead, JobStage, JobStatus
from app.services.downloader import GENERIC_ERROR, is_youtube_url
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


def _fetch(job_id: str) -> Job:
    try:
        return Job.fetch(job_id, connection=get_redis())
    except NoSuchJobError:
        raise HTTPException(status_code=404, detail="Trabajo no encontrado o expirado.")


def _to_read(job: Job) -> JobRead:
    status = _STATUS_MAP.get(job.get_status(refresh=True), JobStatus.queued)
    error = job.meta.get("error")
    if status is JobStatus.failed and not error:
        error = GENERIC_ERROR
    if status in (JobStatus.finished, JobStatus.failed):
        stage = JobStage(status.value)
    else:
        stage = JobStage(job.meta.get("stage") or "queued")
    return JobRead(
        id=job.id,
        status=status,
        stage=stage,
        progress=job.meta.get("progress"),
        title=job.meta.get("title"),
        error=error,
        download_url=f"/jobs/{job.id}/file" if status is JobStatus.finished else None,
    )


@router.post("", response_model=JobRead, status_code=202)
def create_job(payload: JobCreate) -> JobRead:
    url = str(payload.url)
    if not is_youtube_url(url):
        raise HTTPException(status_code=422, detail="Este enlace no es de YouTube. Revisa que lo copiaste completo.")

    settings = get_settings()
    ttl = settings.file_ttl_minutes * 60
    job = get_queue().enqueue(
        convert,
        url,
        payload.format.value,
        payload.quality,
        job_timeout=settings.job_timeout_seconds,
        result_ttl=ttl,
        failure_ttl=ttl,
    )
    return _to_read(job)


@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: str) -> JobRead:
    return _to_read(_fetch(job_id))


@router.get("/{job_id}/file")
def download_file(job_id: str) -> FileResponse:
    job = _fetch(job_id)
    if job.get_status(refresh=True) != "finished" or not job.return_value():
        raise HTTPException(status_code=409, detail="El archivo aún no está listo.")

    result = job.return_value()
    filepath = Path(result["filepath"]).resolve()
    downloads_root = get_settings().downloads_dir.resolve()
    if downloads_root not in filepath.parents or not filepath.exists():
        raise HTTPException(status_code=410, detail="El archivo ya no está disponible.")

    return FileResponse(filepath, filename=f"{result['title']}{filepath.suffix}")

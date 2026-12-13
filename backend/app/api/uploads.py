"""Sube tu archivo: convierte un audio o video propio, sin pasar por YouTube."""

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from pydantic import ValidationError

from app import queue
from app.api.jobs import check_capacity, to_read
from app.config import get_settings
from app.schemas import ConvertOptions, JobRead
from app.services.limits import rate_limit, register_active
from app.services.media import ALLOWED_EXTENSIONS
from app.worker.tasks import convert_file

router = APIRouter(prefix="/uploads", tags=["uploads"])

CHUNK = 1024 * 1024


def _first_message(exc: ValidationError) -> str:
    message = exc.errors()[0].get("msg", "")
    return message.removeprefix("Value error, ") or "Revisa las opciones elegidas."


@router.post(
    "",
    response_model=JobRead,
    status_code=202,
    dependencies=[Depends(rate_limit("jobs", "rate_limit_jobs"))],
)
async def upload_and_convert(
    request: Request,
    file: UploadFile = File(...),
    format: str = Form(...),
    quality: str | None = Form(None),
    start: int | None = Form(None),
    end: int | None = Form(None),
    title: str | None = Form(None),
    artist: str | None = Form(None),
    normalize: bool = Form(False),
    fade: bool = Form(False),
) -> JobRead:
    try:
        options = ConvertOptions(
            format=format,
            quality=quality or None,
            start=start,
            end=end,
            title=title or None,
            artist=artist or None,
            normalize=normalize,
            fade=fade,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=_first_message(exc))

    original = Path(file.filename or "archivo").name
    ext = Path(original).suffix.lower().lstrip(".")
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=422,
            detail="Este tipo de archivo no se puede convertir. Usa MP3, M4A, WAV, MP4, MOV, MKV o WebM.",
        )

    settings = get_settings()
    ip = check_capacity(request)
    max_bytes = settings.max_upload_mb * 1024 * 1024

    # El nombre del archivo en disco lo elegimos nosotros: nunca el que manda el navegador
    job_id = uuid.uuid4().hex
    job_dir = settings.downloads_dir / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    source_name = f"original.{ext}"
    written = 0
    try:
        with open(job_dir / source_name, "wb") as out:
            while chunk := await file.read(CHUNK):
                written += len(chunk)
                if written > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=f"Tu archivo pesa más de {settings.max_upload_mb} MB. Elige uno más liviano o recórtalo antes.",
                    )
                out.write(chunk)
    except HTTPException:
        (job_dir / source_name).unlink(missing_ok=True)
        job_dir.rmdir()
        raise
    if written == 0:
        (job_dir / source_name).unlink(missing_ok=True)
        job_dir.rmdir()
        raise HTTPException(status_code=422, detail="Tu archivo está vacío. Elige otro.")

    ttl = settings.file_ttl_minutes * 60
    job = queue.get_queue().enqueue(
        convert_file,
        source_name,
        original,
        options.format.value,
        options.quality,
        options.start,
        options.end,
        options=options.extras(),
        job_id=job_id,
        job_timeout=settings.job_timeout_seconds,
        result_ttl=ttl,
        failure_ttl=ttl,
    )
    register_active(queue.get_redis(), ip, job.id, settings.job_timeout_seconds + ttl)
    return to_read(job)

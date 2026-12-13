"""Listas de reproducción: ver los videos de una lista y convertir los que la persona elige.

Cada video es un trabajo normal de `convert` en la cola de lotes, con su propio progreso y
archivo. El lote solo recuerda qué trabajos son suyos (en Redis, `batch:<id>`) y, si se pide,
el trabajo que arma el ZIP con todos.
"""

import json
import logging
import re
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from rq.exceptions import NoSuchJobError
from rq.job import Job

from app import queue
from app.api.jobs import NOT_YOUTUBE, _result_file, check_capacity, to_read
from app.config import get_settings
from app.schemas import BatchCreate, BatchItem, BatchRead, PlaylistInfo
from app.services import filecache
from app.services.downloader import NO_LIST, DownloadError, get_playlist, is_youtube_url, playlist_id
from app.services.limits import rate_limit, register_active
from app.worker.tasks import convert, zip_batch

log = logging.getLogger(__name__)

router = APIRouter(tags=["playlists"])

BATCH_EXPIRED = "Esta lista ya no está disponible. Vuelve a cargarla y elige los videos otra vez."
NOT_IN_LIST = "Uno de los videos elegidos ya no está en la lista. Vuelve a cargarla."
TOO_MANY = "Puedes convertir hasta {n} videos de una lista a la vez."
STILL_WORKING = "Espera a que terminen todos los videos para armar el ZIP."
NOTHING_READY = "Ningún video de la lista quedó listo, así que no hay nada que juntar."

_BATCH_ID = re.compile(r"^[a-f0-9]{32}$")


def _key(batch_id: str) -> str:
    return f"batch:{batch_id}"


def _load(batch_id: str) -> dict:
    raw = queue.get_redis().get(_key(batch_id)) if _BATCH_ID.match(batch_id) else None
    if not raw:
        raise HTTPException(status_code=404, detail=BATCH_EXPIRED)
    return json.loads(raw)


def _job(job_id: str | None) -> Job | None:
    if not job_id:
        return None
    try:
        return Job.fetch(job_id, connection=queue.get_redis())
    except NoSuchJobError:
        return None


def _read(record: dict) -> BatchRead:
    items = []
    for entry in record["items"]:
        job = _job(entry["job_id"])
        items.append(BatchItem(video_id=entry["video_id"], title=entry["title"], job=to_read(job) if job else None))
    zip_job = _job(record.get("zip_job_id"))
    return BatchRead(
        id=record["id"],
        title=record["title"],
        format=record["format"],
        items=items,
        zip=to_read(zip_job) if zip_job else None,
    )


@router.get(
    "/playlist",
    response_model=PlaylistInfo,
    dependencies=[Depends(rate_limit("info", "rate_limit_info"))],
)
def playlist(url: str = Query(..., max_length=2048)) -> PlaylistInfo:
    if not is_youtube_url(url):
        raise HTTPException(status_code=422, detail=NOT_YOUTUBE)
    list_id = playlist_id(url)  # antes de limpiar el enlace, que quita `list=`
    if not list_id:
        raise HTTPException(status_code=422, detail=NO_LIST)
    settings = get_settings()
    try:
        data = get_playlist(
            list_id, settings.max_playlist_items, settings.max_duration_seconds, settings.max_playlist_listing
        )
    except DownloadError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return PlaylistInfo(**data)


@router.post(
    "/batches",
    response_model=BatchRead,
    status_code=202,
    dependencies=[Depends(rate_limit("batches", "rate_limit_batches"))],
)
def create_batch(payload: BatchCreate, request: Request) -> BatchRead:
    settings = get_settings()
    if len(payload.video_ids) > settings.max_playlist_items:
        raise HTTPException(status_code=422, detail=TOO_MANY.format(n=settings.max_playlist_items))

    # Se vuelve a leer la lista (casi siempre desde la caché de la vista previa) para convertir
    # solo videos que de verdad están en ella y se pueden convertir
    try:
        playlist = get_playlist(
            payload.list_id,
            settings.max_playlist_items,
            settings.max_duration_seconds,
            settings.max_playlist_listing,
        )
    except DownloadError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    by_id = {item["id"]: item for item in playlist["items"]}
    chosen = []
    for vid in payload.video_ids:
        item = by_id.get(vid)
        if not item:
            raise HTTPException(status_code=422, detail=NOT_IN_LIST)
        if not item["available"]:
            raise HTTPException(status_code=422, detail=f"«{item['title']}» no está disponible. Quítalo de la selección.")
        if item["too_long"]:
            raise HTTPException(status_code=422, detail=f"«{item['title']}» dura demasiado. Quítalo de la selección.")
        chosen.append(item)

    ip = check_capacity(request)
    fmt = payload.format.value
    extras = payload.options().extras()
    ttl = settings.file_ttl_minutes * 60
    batch_queue = queue.get_batch_queue()
    entries = []
    last_enqueued = None
    for item in chosen:
        vid = item["id"]
        key = filecache.cache_key(vid, fmt, payload.quality, None, None, extras)
        job = _job(filecache.lookup(key))
        # Se reusa un trabajo igual que sigue en curso, o que terminó y su archivo sigue ahí
        reusable = job and (
            job.get_status(refresh=True) in ("queued", "started", "deferred", "scheduled") or _result_file(job)
        )
        if not reusable:
            job = batch_queue.enqueue(
                convert,
                f"https://www.youtube.com/watch?v={vid}",
                fmt,
                payload.quality,
                None,
                None,
                options=extras,
                job_timeout=settings.job_timeout_seconds,
                result_ttl=ttl,
                failure_ttl=ttl,
            )
            last_enqueued = job
        entries.append({"video_id": vid, "title": item["title"], "job_id": job.id})

    # Lo que puede tardar la lista entera, más lo que dura el archivo
    keep = ttl + settings.job_timeout_seconds * len(entries)
    record = {"id": uuid4().hex, "title": playlist["title"], "format": fmt, "items": entries, "zip_job_id": None}
    redis = queue.get_redis()
    redis.set(_key(record["id"]), json.dumps(record), ex=keep)
    # La lista cuenta como una sola conversión en curso: su último video es el que termina al final
    if last_enqueued:
        register_active(redis, ip, last_enqueued.id, keep)
    log.info("Lista en cola", extra={"batch_id": record["id"], "videos": len(entries)})
    return _read(record)


@router.get("/batches/{batch_id}", response_model=BatchRead)
def get_batch(batch_id: str) -> BatchRead:
    return _read(_load(batch_id))


def _zip_name(title: str) -> str:
    cleaned = "".join("_" if c in '/\\:*?"<>|' or ord(c) < 32 else c for c in title).strip(" .")
    return f"{cleaned[:150] or 'lista'}.zip"


@router.post("/batches/{batch_id}/zip", response_model=BatchRead, status_code=202)
def create_zip(batch_id: str) -> BatchRead:
    """Arma el ZIP con los videos que terminaron. No consulta a YouTube: solo junta archivos."""
    record = _load(batch_id)
    current = _job(record.get("zip_job_id"))
    if current and current.get_status(refresh=True) not in ("failed", "stopped", "canceled"):
        return _read(record)  # ya está pedido o listo

    done = []
    for entry in record["items"]:
        job = _job(entry["job_id"])
        status = job.get_status(refresh=True) if job else None
        if status in ("queued", "started", "deferred", "scheduled"):
            raise HTTPException(status_code=409, detail=STILL_WORKING)
        if status == "finished":
            done.append(job.id)
    if not done:
        raise HTTPException(status_code=409, detail=NOTHING_READY)

    settings = get_settings()
    ttl = settings.file_ttl_minutes * 60
    zip_job = queue.get_queue().enqueue(
        zip_batch,
        done,
        record["title"],
        _zip_name(record["title"]),
        job_timeout=settings.job_timeout_seconds,
        result_ttl=ttl,
        failure_ttl=ttl,
    )
    record["zip_job_id"] = zip_job.id
    redis = queue.get_redis()
    redis.set(_key(batch_id), json.dumps(record), keepttl=True)
    return _read(record)

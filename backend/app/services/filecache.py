"""Reusar un archivo ya convertido: mismo video, formato, calidad, tramo y opciones.

Guarda en Redis clave -> job_id mientras el archivo siga disponible (FILE_TTL_MINUTES).
"""

import hashlib
import json
import logging

from app import queue

log = logging.getLogger(__name__)


def cache_key(video_id: str, fmt: str, quality: str | None, start: int | None, end: int | None, extras: dict) -> str:
    raw = json.dumps([video_id, fmt, quality, start, end, extras], sort_keys=True)
    return "filecache:" + hashlib.sha256(raw.encode()).hexdigest()[:32]


def remember(key: str, job_id: str, ttl: int) -> None:
    try:
        queue.get_redis().set(key, job_id, ex=ttl)
    except Exception:
        log.warning("No se pudo guardar el archivo en la caché", exc_info=True)


def lookup(key: str) -> str | None:
    try:
        raw = queue.get_redis().get(key)
    except Exception:
        return None
    if raw is None:
        return None
    return raw.decode() if isinstance(raw, bytes) else raw

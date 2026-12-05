"""Límites por IP guardados en Redis: peticiones por ventana y conversiones en curso."""

import math
import time

from fastapi import HTTPException, Request
from redis import Redis
from rq.exceptions import NoSuchJobError
from rq.job import Job

from app import queue
from app.config import get_settings

ACTIVE_STATUSES = {"queued", "started", "deferred", "scheduled"}


def client_ip(request: Request) -> str:
    # Con FORWARDED_ALLOW_IPS, uvicorn ya reemplazó request.client por la IP de X-Forwarded-For
    return request.client.host if request.client else "desconocida"


def hit(redis: Redis, bucket: str, ip: str, limit: int, window: int) -> int | None:
    """Cuenta una petición. Si se pasó del límite, devuelve los segundos que faltan."""
    now = int(time.time())
    window_start = now - now % window
    key = f"ratelimit:{bucket}:{ip}:{window_start}"
    pipe = redis.pipeline()
    pipe.incr(key)
    pipe.expire(key, window)
    count, _ = pipe.execute()
    if count > limit:
        return window_start + window - now
    return None


def _wait_text(seconds: int) -> str:
    minutes = max(1, math.ceil(seconds / 60))
    return "1 minuto" if minutes == 1 else f"{minutes} minutos"


def rate_limit(bucket: str, limit_setting: str):
    """Dependencia de FastAPI que responde 429 cuando una IP supera su límite."""

    def dependency(request: Request) -> None:
        settings = get_settings()
        wait = hit(
            queue.get_redis(),
            bucket,
            client_ip(request),
            getattr(settings, limit_setting),
            settings.rate_limit_window_seconds,
        )
        if wait:
            raise HTTPException(
                status_code=429,
                detail=f"Hiciste muchas solicitudes seguidas. Espera {_wait_text(wait)} y vuelve a intentarlo.",
                headers={"Retry-After": str(wait)},
            )

    return dependency


def _job_status(redis: Redis, job_id: str) -> str | None:
    try:
        return Job.fetch(job_id, connection=redis).get_status()
    except NoSuchJobError:
        return None


def active_jobs(redis: Redis, ip: str) -> list[str]:
    """Conversiones de esta IP que siguen en cola o en proceso (limpia las terminadas)."""
    key = f"active_jobs:{ip}"
    alive = []
    for raw in redis.smembers(key):
        job_id = raw.decode() if isinstance(raw, bytes) else raw
        if _job_status(redis, job_id) in ACTIVE_STATUSES:
            alive.append(job_id)
        else:
            redis.srem(key, job_id)
    return alive


def register_active(redis: Redis, ip: str, job_id: str, ttl: int) -> None:
    key = f"active_jobs:{ip}"
    redis.sadd(key, job_id)
    redis.expire(key, ttl)

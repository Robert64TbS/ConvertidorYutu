"""Límites por IP guardados en Redis: peticiones por ventana deslizante y conversiones en curso."""

import ipaddress
import math
import time
import uuid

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


def ip_group(ip: str) -> str:
    """Las IPv6 se agrupan por /64: una sola conexión casera suele tener millones de ellas."""
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return ip
    if isinstance(addr, ipaddress.IPv6Address):
        # Una IPv4 escrita como IPv6 (::ffff:1.2.3.4) cuenta como esa IPv4
        if addr.ipv4_mapped:
            return str(addr.ipv4_mapped)
        return str(ipaddress.ip_network(f"{addr}/64", strict=False))
    return str(addr)


def hit(redis: Redis, bucket: str, ip: str, limit: int, window: int) -> int | None:
    """Cuenta una petición en una ventana deslizante.

    Si se pasó del límite, devuelve los segundos que faltan para que se libere un cupo
    (la petición rechazada no se cuenta).
    """
    now = time.time()
    key = f"ratelimit:{bucket}:{ip_group(ip)}"
    member = f"{now}:{uuid.uuid4().hex}"
    pipe = redis.pipeline()
    pipe.zremrangebyscore(key, 0, now - window)
    pipe.zadd(key, {member: now})
    pipe.zcard(key)
    pipe.expire(key, window)
    _, _, count, _ = pipe.execute()
    if count <= limit:
        return None

    redis.zrem(key, member)
    oldest = redis.zrange(key, 0, 0, withscores=True)
    oldest_at = oldest[0][1] if oldest else now
    return min(window, max(1, math.ceil(oldest_at + window - now)))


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
    key = f"active_jobs:{ip_group(ip)}"
    alive = []
    for raw in redis.smembers(key):
        job_id = raw.decode() if isinstance(raw, bytes) else raw
        if _job_status(redis, job_id) in ACTIVE_STATUSES:
            alive.append(job_id)
        else:
            redis.srem(key, job_id)
    return alive


def register_active(redis: Redis, ip: str, job_id: str, ttl: int) -> None:
    key = f"active_jobs:{ip_group(ip)}"
    redis.sadd(key, job_id)
    redis.expire(key, ttl)

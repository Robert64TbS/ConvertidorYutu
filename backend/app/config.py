from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    redis_url: str = "redis://localhost:6379/0"
    queue_name: str = "conversions"

    downloads_dir: Path = Path("downloads")
    # Duración máxima del video aceptado (segundos)
    max_duration_seconds: int = 30 * 60
    # Minutos que se conserva un archivo convertido antes de borrarse
    file_ttl_minutes: int = 30
    # Tiempo máximo que puede tardar un trabajo (segundos)
    job_timeout_seconds: int = 15 * 60
    # Cada cuántos minutos el servicio `cleaner` borra archivos vencidos
    cleanup_interval_minutes: int = 5

    # Límites por IP, contados en ventanas de RATE_LIMIT_WINDOW_SECONDS
    rate_limit_window_seconds: int = 10 * 60
    rate_limit_jobs: int = 10  # conversiones por ventana
    rate_limit_info: int = 40  # vistas previas por ventana
    max_active_jobs_per_ip: int = 2  # conversiones en curso a la vez

    # En .env se escribe como JSON: CORS_ORIGINS=["http://localhost:5173"]
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()

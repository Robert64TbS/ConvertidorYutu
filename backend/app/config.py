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

    # En .env se escribe como JSON: CORS_ORIGINS=["http://localhost:5173"]
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()

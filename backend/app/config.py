from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    redis_url: str = "redis://localhost:6379/0"
    queue_name: str = "conversions"
    # Cola de los videos de una lista. El worker la atiende después de `queue_name`, así una
    # lista larga no hace esperar a quien convierte un solo video.
    batch_queue_name: str = "lotes"

    downloads_dir: Path = Path("downloads")
    # Duración máxima del video aceptado (segundos)
    max_duration_seconds: int = 60 * 60
    # Tamaño máximo del archivo que se baja de YouTube (MB). Un video de 1 h en 1080p suele pasar de 500 MB
    max_filesize_mb: int = 1500
    # Tamaño máximo de un archivo propio subido con "Sube tu archivo" (MB)
    max_upload_mb: int = 200
    # Minutos que se conserva un archivo convertido antes de borrarse
    file_ttl_minutes: int = 30
    # Tiempo máximo que puede tardar un trabajo (segundos). Alcanza para un MP4 de 1 h en 1080p
    job_timeout_seconds: int = 30 * 60
    # Cada cuántos minutos el servicio `cleaner` borra archivos vencidos
    cleanup_interval_minutes: int = 5

    # Segundos que se guarda en Redis la información de un video (una sola consulta a YouTube
    # por conversión). Corto a propósito: las URLs de descarga de YouTube vencen.
    info_cache_seconds: int = 10 * 60
    # Si falla la conexión con YouTube, se reintenta una vez después de estos segundos
    network_retry_seconds: int = 10

    # SponsorBlock: marcas de las partes sin música de los videoclips ("Solo la canción")
    sponsorblock_api: str = "https://sponsor.ajay.app"
    sponsorblock_timeout_seconds: float = 3.0

    # Límites por IP, contados en una ventana deslizante de RATE_LIMIT_WINDOW_SECONDS
    rate_limit_window_seconds: int = 10 * 60
    rate_limit_jobs: int = 10  # conversiones por ventana
    rate_limit_info: int = 40  # vistas previas por ventana
    rate_limit_batches: int = 3  # listas convertidas por ventana
    max_active_jobs_per_ip: int = 2  # conversiones en curso a la vez (una lista cuenta como una)

    # Listas de reproducción: se muestran hasta MAX_PLAYLIST_LISTING videos y se pueden
    # marcar y convertir hasta MAX_PLAYLIST_ITEMS de una vez
    max_playlist_items: int = 25
    max_playlist_listing: int = 200

    # En .env se escribe como JSON: CORS_ORIGINS=["http://localhost:5173"]
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()

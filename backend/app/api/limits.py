from fastapi import APIRouter

from app.config import get_settings
from app.schemas import Limits
from app.services.quality import (
    AUDIO_QUALITIES,
    DEFAULT_AUDIO_QUALITY,
    DEFAULT_VIDEO_QUALITY,
    VIDEO_QUALITIES,
)

router = APIRouter(tags=["limits"])


@router.get("/limits", response_model=Limits)
def limits() -> Limits:
    """Lo que la interfaz necesita saber antes de tener un video (por ejemplo, al subir uno)."""
    s = get_settings()
    return Limits(
        max_duration=s.max_duration_seconds,
        max_upload_mb=s.max_upload_mb,
        file_ttl_minutes=s.file_ttl_minutes,
        audio_qualities=[{"id": q, "label": l, "detail": d} for q, (l, d) in AUDIO_QUALITIES.items()],
        video_qualities=[{"id": q, "label": l, "detail": d} for q, (l, d) in VIDEO_QUALITIES.items()],
        default_audio_quality=DEFAULT_AUDIO_QUALITY,
        default_video_quality=DEFAULT_VIDEO_QUALITY,
        max_playlist_items=s.max_playlist_items,
    )

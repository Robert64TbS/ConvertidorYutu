import logging

from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import get_settings
from app.schemas import VideoInfo
from app.services import sponsorblock
from app.services.downloader import DownloadError, canonical_url, get_video_info, is_youtube_url
from app.services.limits import rate_limit

log = logging.getLogger(__name__)

router = APIRouter(tags=["info"])

NOT_YOUTUBE = "Este enlace no es de YouTube. Revisa que lo copiaste completo."


@router.get(
    "/info",
    response_model=VideoInfo,
    dependencies=[Depends(rate_limit("info", "rate_limit_info"))],
)
def video_info(url: str = Query(..., max_length=2048)) -> VideoInfo:
    if not is_youtube_url(url):
        raise HTTPException(status_code=422, detail=NOT_YOUTUBE)
    try:
        data = get_video_info(canonical_url(url), get_settings().max_duration_seconds)
    except DownloadError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    # "Solo la canción" se ofrece únicamente si SponsorBlock marcó las partes sin música
    try:
        data["has_music_marks"] = sponsorblock.has_music_marks(data.get("id") or "")
    except Exception:
        log.warning("Falló la consulta a SponsorBlock", exc_info=True)
        data["has_music_marks"] = False
    return VideoInfo(**data)

from fastapi import APIRouter, HTTPException, Query

from app.config import get_settings
from app.schemas import VideoInfo
from app.services.downloader import DownloadError, get_video_info, is_youtube_url

router = APIRouter(tags=["info"])


@router.get("/info", response_model=VideoInfo)
def video_info(url: str = Query(..., max_length=2048)) -> VideoInfo:
    if not is_youtube_url(url):
        raise HTTPException(status_code=422, detail="Este enlace no es de YouTube. Revisa que lo copiaste completo.")
    try:
        data = get_video_info(url, get_settings().max_duration_seconds)
    except DownloadError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return VideoInfo(**data)

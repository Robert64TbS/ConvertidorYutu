"""Consulta a SponsorBlock si un video tiene marcadas las partes sin música.

Solo con esas marcas tiene sentido ofrecer "Solo la canción". Cualquier fallo (sin
conexión, API caída, respuesta rara) se toma como "sin marcas": la opción no aparece.
"""

import json
import logging
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import queue
from app.config import get_settings

log = logging.getLogger(__name__)

CATEGORY = "music_offtopic"
# Las marcas cambian poco: una hora de caché evita consultar en cada vista previa
CACHE_SECONDS = 60 * 60
_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _query(video_id: str) -> bool:
    settings = get_settings()
    params = urlencode({"videoID": video_id, "categories": json.dumps([CATEGORY])})
    request = Request(
        f"{settings.sponsorblock_api.rstrip('/')}/api/skipSegments?{params}",
        headers={"User-Agent": "ConvertidorYoutube"},
    )
    try:
        with urlopen(request, timeout=settings.sponsorblock_timeout_seconds) as response:
            segments = json.load(response)
    except HTTPError as exc:
        if exc.code == 404:  # SponsorBlock responde 404 cuando no hay marcas
            return False
        raise
    return any(s.get("category") == CATEGORY for s in segments if isinstance(s, dict))


def has_music_marks(video_id: str) -> bool:
    if not _ID_RE.match(video_id or ""):
        return False
    key = f"sponsorblock:{video_id}"
    try:
        cached = queue.get_redis().get(key)
        if cached is not None:
            return cached in (b"1", "1")
    except Exception:
        log.warning("No se pudo leer la caché de SponsorBlock", exc_info=True)

    try:
        marked = _query(video_id)
    except Exception:
        log.info("SponsorBlock no respondió; se oculta 'Solo la canción'", exc_info=True)
        return False

    try:
        queue.get_redis().set(key, "1" if marked else "0", ex=CACHE_SECONDS)
    except Exception:
        pass
    return marked

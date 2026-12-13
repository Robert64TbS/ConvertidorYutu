"""Vista previa, calidades, metadatos y errores amables (yt-dlp simulado)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from yt_dlp.utils import DownloadError as YtDlpError

from app.main import app
from app.services import downloader
from app.services.downloader import (
    DownloadError,
    build_options,
    fetch_info,
    friendly_error,
    summarize_info,
)
from app.services.quality import available_video_qualities, pick_default_video_quality

client = TestClient(app)

URL = "https://www.youtube.com/watch?v=abc123"

RAW_INFO = {
    "id": "abc123",
    "title": "Mi canción",
    "channel": "Mi canal",
    "duration": 222,
    "thumbnail": "https://i.ytimg.com/vi/abc123/hqdefault.jpg",
    "formats": [
        {"height": 360, "vcodec": "avc1"},
        {"height": 720, "vcodec": "avc1"},
        {"height": None, "vcodec": "none"},  # solo audio
    ],
}


class FakeYDL:
    """Sustituto de YoutubeDL que devuelve una respuesta fija o lanza un error."""

    response: dict | Exception = RAW_INFO

    def __init__(self, opts):
        self.opts = opts

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    @staticmethod
    def sanitize_info(info, remove_private_keys=False):
        return info

    def extract_info(self, url, download=False):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


@pytest.fixture
def fake_ydl(monkeypatch):
    monkeypatch.setattr(downloader, "YoutubeDL", FakeYDL)
    FakeYDL.response = RAW_INFO
    return FakeYDL


# --- calidades -------------------------------------------------------------


def test_video_qualities_only_up_to_what_the_video_has():
    assert available_video_qualities({360, 720}) == ["360", "480", "720"]
    assert available_video_qualities({2160}) == ["360", "480", "720", "1080"]
    assert available_video_qualities(set()) == []


def test_default_video_quality_falls_back_below_720():
    assert pick_default_video_quality(["360", "480", "720", "1080"]) == "720"
    assert pick_default_video_quality(["360", "480"]) == "480"
    assert pick_default_video_quality([]) is None


# --- resumen de información ----------------------------------------------


def test_summarize_info():
    data = summarize_info(RAW_INFO, max_duration=1800)
    assert data["title"] == "Mi canción"
    assert data["channel"] == "Mi canal"
    assert data["duration"] == 222
    assert data["too_long"] is False
    assert [q["id"] for q in data["video_qualities"]] == ["360", "480", "720"]
    assert data["video_qualities"][2] == {"id": "720", "label": "Alta", "detail": "720p"}
    assert data["default_audio_quality"] == "192"
    assert data["default_video_quality"] == "720"


def test_summarize_info_marks_too_long():
    assert summarize_info(RAW_INFO, max_duration=60)["too_long"] is True


def test_channel_falls_back_to_uploader():
    raw = RAW_INFO | {"channel": None, "uploader": "Subidor"}
    assert summarize_info(raw, 1800)["channel"] == "Subidor"


# --- fetch_info -------------------------------------------------------------


def test_fetch_info_rejects_playlists(fake_ydl):
    fake_ydl.response = {"_type": "playlist", "id": "PL1"}
    with pytest.raises(DownloadError, match="lista de reproducción"):
        fetch_info(URL)


def test_fetch_info_rejects_live(fake_ydl):
    fake_ydl.response = RAW_INFO | {"is_live": True}
    with pytest.raises(DownloadError, match="en vivo"):
        fetch_info(URL)


def test_fetch_info_translates_ytdlp_errors(fake_ydl):
    fake_ydl.response = YtDlpError("ERROR: [youtube] abc123: Private video. Sign in if you've been granted access")
    with pytest.raises(DownloadError, match="privado"):
        fetch_info(URL)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Sign in to confirm your age", "restricción de edad"),
        ("Join this channel to get access to members-only content", "solo para miembros"),
        ("Video unavailable", "ya no está disponible"),
        ("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed", "conectar con YouTube"),
        ("algo totalmente inesperado", "No pudimos leer este video"),
    ],
)
def test_friendly_error(raw, expected):
    assert expected in friendly_error(Exception(raw))


# --- endpoint /info ---------------------------------------------------------


def test_info_endpoint(fake_ydl):
    response = client.get("/info", params={"url": URL})
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Mi canción"
    assert body["default_video_quality"] == "720"


def test_info_endpoint_rejects_non_youtube():
    response = client.get("/info", params={"url": "https://vimeo.com/1"})
    assert response.status_code == 422
    assert "no es de YouTube" in response.json()["detail"]


def test_info_endpoint_returns_friendly_error(fake_ydl):
    fake_ydl.response = YtDlpError("Private video")
    response = client.get("/info", params={"url": URL})
    assert response.status_code == 422
    assert "privado" in response.json()["detail"]


# --- validación de calidad al crear trabajos -----------------------------


@pytest.mark.parametrize(
    "fmt,quality",
    # 320 ya no se ofrece: YouTube guarda el audio en unos 160 kbps
    [("mp3", "720"), ("mp4", "192"), ("mp3", "999"), ("mp3", "320"), ("m4a", "192")],
)
def test_job_rejects_quality_of_wrong_format(fmt, quality):
    response = client.post("/jobs", json={"url": URL, "format": fmt, "quality": quality})
    assert response.status_code == 422


# --- opciones de yt-dlp -----------------------------------------------------


def test_mp3_options_use_bitrate_and_embed_metadata():
    opts = build_options("mp3", Path("out"), quality="128")
    keys = [p["key"] for p in opts["postprocessors"]]
    assert opts["postprocessors"][0]["preferredquality"] == "128"
    assert opts["writethumbnail"] is True
    assert keys == ["FFmpegExtractAudio", "FFmpegThumbnailsConvertor", "FFmpegMetadata", "EmbedThumbnail"]


def test_mp3_defaults_to_192():
    opts = build_options("mp3", Path("out"))
    assert opts["postprocessors"][0]["preferredquality"] == "192"


def test_mp4_options_cap_height():
    opts = build_options("mp4", Path("out"), quality="480")
    assert "height<=480" in opts["format"]
    assert "height<=1080" not in opts["format"]
    assert opts["merge_output_format"] == "mp4"


def test_mp4_defaults_to_720():
    assert "height<=720" in build_options("mp4", Path("out"))["format"]

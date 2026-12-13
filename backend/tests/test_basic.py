from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.downloader import build_options, is_youtube_url

client = TestClient(app)


def test_health_without_workers_is_degraded():
    # En las pruebas hay Redis (simulado) pero ningún worker escuchando
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "degraded", "redis": True, "workers": 0}


def test_health_with_worker(monkeypatch):
    monkeypatch.setattr("app.main.Worker.count", lambda connection: 1)
    assert client.get("/health").json() == {"status": "ok", "redis": True, "workers": 1}


def test_health_without_redis(monkeypatch):
    class Broken:
        def ping(self):
            raise ConnectionError

    monkeypatch.setattr("app.queue.get_redis", lambda: Broken())
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["redis"] is False


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", True),
        ("https://youtu.be/dQw4w9WgXcQ", True),
        ("https://music.youtube.com/watch?v=abc", True),
        ("https://vimeo.com/123", False),
        ("https://youtube.com.evil.com/watch?v=abc", False),
    ],
)
def test_is_youtube_url(url, expected):
    assert is_youtube_url(url) is expected


def test_rejects_non_youtube_url():
    response = client.post("/jobs", json={"url": "https://vimeo.com/123", "format": "mp3"})
    assert response.status_code == 422


def test_mp3_options_extract_audio():
    opts = build_options("mp3", Path("out"))
    assert opts["postprocessors"][0]["preferredcodec"] == "mp3"


def test_mp4_options_merge_to_mp4():
    opts = build_options("mp4", Path("out"))
    assert opts["merge_output_format"] == "mp4"


def test_defaults_allow_videos_of_one_hour(monkeypatch):
    # Videos de hasta 60 min: el trabajo y el tamaño tienen que alcanzar para un MP4 de 1 h en 1080p
    from app.config import Settings

    for name in ("MAX_DURATION_SECONDS", "JOB_TIMEOUT_SECONDS", "MAX_FILESIZE_MB"):
        monkeypatch.delenv(name, raising=False)
    s = Settings(_env_file=None)
    assert s.max_duration_seconds == 60 * 60
    assert s.job_timeout_seconds >= 30 * 60
    assert s.max_filesize_mb >= 1500

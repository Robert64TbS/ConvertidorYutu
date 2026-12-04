from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.downloader import build_options, is_youtube_url

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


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

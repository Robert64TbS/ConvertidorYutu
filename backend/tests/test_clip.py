"""Recorte de un fragmento (inicio/fin) antes de convertir."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.downloader import DownloadError, build_options, resolve_clip

client = TestClient(app)

URL = "https://www.youtube.com/watch?v=abc123"


# --- resolve_clip -----------------------------------------------------------


def test_no_range_means_whole_video():
    assert resolve_clip(None, None, duration=222) is None


def test_range_inside_video():
    assert resolve_clip(30, 90, duration=222) == (30.0, 90.0)


def test_only_start_goes_to_the_end():
    assert resolve_clip(30, None, duration=222) == (30.0, 222.0)


def test_only_end_starts_at_zero():
    assert resolve_clip(None, 60, duration=222) == (0.0, 60.0)


def test_end_after_video_is_clamped():
    assert resolve_clip(30, 999, duration=222) == (30.0, 222.0)


def test_full_range_is_whole_video():
    assert resolve_clip(0, 222, duration=222) is None
    assert resolve_clip(0, 500, duration=222) is None


def test_start_after_video_end_is_rejected():
    with pytest.raises(DownloadError, match="inicio más temprano"):
        resolve_clip(300, None, duration=222)


def test_unknown_duration_keeps_open_end():
    assert resolve_clip(10, None, duration=0) == (10.0, float("inf"))


def test_long_video_is_ok_if_the_clip_is_short():
    assert resolve_clip(0, 600, duration=3 * 3600, max_duration=1800) == (0.0, 600.0)


def test_clip_longer_than_max_is_rejected():
    with pytest.raises(DownloadError, match="El fragmento dura 40 min.*más corto"):
        resolve_clip(0, 2400, duration=3600, max_duration=1800)


def test_whole_long_video_suggests_trimming():
    with pytest.raises(DownloadError, match="El video dura 60 min.*solo una parte"):
        resolve_clip(None, None, duration=3600, max_duration=1800)


# --- opciones de yt-dlp -----------------------------------------------------


def test_options_without_clip_have_no_ranges():
    opts = build_options("mp4", Path("out"))
    assert "download_ranges" not in opts
    assert "force_keyframes_at_cuts" not in opts


def test_mp4_clip_cuts_exactly():
    opts = build_options("mp4", Path("out"), clip=(30.0, 90.0))
    ranges = list(opts["download_ranges"]({}, None))
    assert ranges == [{"start_time": 30.0, "end_time": 90.0}]
    assert opts["force_keyframes_at_cuts"] is True


def test_mp3_clip_prefers_m4a_and_does_not_force_keyframes():
    opts = build_options("mp3", Path("out"), clip=(30.0, 90.0))
    assert "download_ranges" in opts
    assert "force_keyframes_at_cuts" not in opts
    # Con WebM/Opus el inicio del recorte se ignoraba (probado con YouTube real)
    assert opts["format"].startswith("bestaudio[ext=m4a]")


def test_mp3_without_clip_keeps_best_audio():
    assert build_options("mp3", Path("out"))["format"] == "bestaudio/best"


# --- validación al crear trabajos -------------------------------------------


@pytest.mark.parametrize(
    "start,end",
    [(90, 30), (30, 30), (-5, 30), (None, 0)],
)
def test_job_rejects_bad_ranges(start, end):
    response = client.post("/jobs", json={"url": URL, "format": "mp3", "start": start, "end": end})
    assert response.status_code == 422


def test_job_accepts_range_and_passes_it_to_the_task():
    response = client.post("/jobs", json={"url": URL, "format": "mp4", "start": 30, "end": 90})
    assert response.status_code == 202

    from rq.job import Job

    from app import queue

    job = Job.fetch(response.json()["id"], connection=queue.get_redis())
    assert job.args == (URL, "mp4", None, 30, 90)
    # Las opciones extra viajan aparte, con valores por defecto
    assert job.kwargs["options"] == {
        "title": None,
        "artist": None,
        "only_music": False,
        "normalize": False,
        "fade": False,
        "split_chapters": False,
    }

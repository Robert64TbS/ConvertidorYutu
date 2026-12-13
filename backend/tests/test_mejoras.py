"""Mejoras del análisis: enlaces limpios, M4A, opciones extra, caché, límites, subidas."""

import io
import json
from pathlib import Path
from urllib.error import HTTPError

import pytest
from fastapi.testclient import TestClient
from rq.job import Job

from app import queue
from app.config import get_settings
from app.main import app
from app.services import filecache, media, sponsorblock
from app.services.clips import clip_suffix
from app.services.downloader import (
    DownloadError,
    audio_filters,
    build_options,
    canonical_url,
    expected_parts,
    is_creative_commons,
    size_guard,
    summarize_info,
    video_id,
)
from app.services.limits import hit, ip_group

client = TestClient(app)

VID = "dQw4w9WgXcQ"
URL = f"https://www.youtube.com/watch?v={VID}"


@pytest.fixture
def settings(monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "rate_limit_jobs", 100)
    monkeypatch.setattr(s, "max_active_jobs_per_ip", 100)
    return s


# --- enlaces ----------------------------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        f"https://youtu.be/{VID}?si=abc&t=95",
        f"https://www.youtube.com/watch?v={VID}&list=PL123&index=4",
        f"https://m.youtube.com/watch?feature=share&v={VID}",
        f"https://www.youtube.com/shorts/{VID}",
        f"https://www.youtube.com/embed/{VID}?start=10",
        f"https://www.youtube.com/live/{VID}",
    ],
)
def test_canonical_url_keeps_only_the_video(url):
    assert video_id(url) == VID
    assert canonical_url(url) == URL


def test_canonical_url_leaves_unknown_links_alone():
    odd = "https://www.youtube.com/watch?v=abc123"
    assert video_id(odd) is None
    assert canonical_url(odd) == odd


def test_job_uses_the_clean_link(settings):
    response = client.post("/jobs", json={"url": f"https://youtu.be/{VID}?si=x", "format": "mp3"})
    job = Job.fetch(response.json()["id"], connection=queue.get_redis())
    assert job.args[0] == URL


# --- información del video ---------------------------------------------------


def test_summarize_info_includes_chapters_and_license():
    info = {
        "id": VID,
        "title": "Concierto",
        "duration": 300,
        "license": "Creative Commons Attribution license (reuse allowed)",
        "chapters": [
            {"title": "Intro", "start_time": 0, "end_time": 30},
            {"title": "", "start_time": 30, "end_time": 300},
            {"title": "Vacío", "start_time": 300, "end_time": 300.5},
        ],
    }
    data = summarize_info(info, max_duration=1800)
    assert data["chapters"] == [
        {"title": "Intro", "start": 0, "end": 30},
        {"title": "Capítulo 2", "start": 30, "end": 300},
    ]
    assert data["creative_commons"] is True


def test_standard_license_is_not_creative_commons():
    assert is_creative_commons("Standard YouTube License") is False
    assert is_creative_commons(None) is False


# --- SponsorBlock -------------------------------------------------------------


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_music_marks_found(monkeypatch):
    body = json.dumps([{"category": "music_offtopic", "segment": [0, 20]}]).encode()
    calls = []

    def fake_urlopen(request, timeout):
        calls.append(request.full_url)
        return FakeResponse(body)

    monkeypatch.setattr(sponsorblock, "urlopen", fake_urlopen)
    assert sponsorblock.has_music_marks(VID) is True
    # La segunda vez sale de la caché
    assert sponsorblock.has_music_marks(VID) is True
    assert len(calls) == 1
    assert f"videoID={VID}" in calls[0]


def test_no_marks_is_404(monkeypatch):
    def fake_urlopen(request, timeout):
        raise HTTPError(request.full_url, 404, "Not Found", {}, None)

    monkeypatch.setattr(sponsorblock, "urlopen", fake_urlopen)
    assert sponsorblock.has_music_marks(VID) is False


def test_sponsorblock_down_hides_the_option(monkeypatch):
    def fake_urlopen(request, timeout):
        raise TimeoutError

    monkeypatch.setattr(sponsorblock, "urlopen", fake_urlopen)
    assert sponsorblock.has_music_marks(VID) is False


def test_invalid_id_never_calls_sponsorblock(monkeypatch):
    monkeypatch.setattr(sponsorblock, "urlopen", lambda *a, **k: pytest.fail("no debía llamar"))
    assert sponsorblock.has_music_marks("../../etc") is False


# --- opciones de yt-dlp -------------------------------------------------------


def test_m4a_copies_original_audio():
    opts = build_options("m4a", Path("out"))
    extract = opts["postprocessors"][0]
    assert extract == {"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}
    assert opts["format"].startswith("bestaudio[ext=m4a]")
    assert "postprocessor_args" not in opts


def test_only_music_removes_marked_parts():
    opts = build_options("mp3", Path("out"), only_music=True, sponsorblock_api="https://sb.example")
    by_key = {p["key"]: p for p in opts["postprocessors"]}
    assert by_key["SponsorBlock"]["categories"] == ["music_offtopic"]
    assert by_key["SponsorBlock"]["api"] == "https://sb.example"
    assert by_key["ModifyChapters"]["remove_sponsor_segments"] == ["music_offtopic"]
    keys = [p["key"] for p in opts["postprocessors"]]
    # Se recorta después de convertir y antes de escribir las etiquetas
    assert keys.index("FFmpegExtractAudio") < keys.index("ModifyChapters") < keys.index("FFmpegMetadata")


def test_normalize_and_fade_filters():
    opts = build_options("mp3", Path("out"), clip=(10.0, 40.0), normalize=True, fade=True)
    args = opts["postprocessor_args"]["extractaudio"]
    assert args[0] == "-af"
    assert args[1].startswith("loudnorm")
    assert "afade=t=out:st=29.00:d=1" in args[1]


def test_fade_needs_a_known_length():
    assert audio_filters(False, True, None) == []
    assert audio_filters(True, False, None) == ["loudnorm=I=-14:TP=-1.5:LRA=11"]


def test_split_chapters_uses_its_own_folder():
    opts = build_options("mp3", Path("out"), split_chapters=True)
    assert opts["postprocessors"][-1]["key"] == "FFmpegSplitChapters"
    assert "capitulos" in opts["outtmpl"]["chapter"]


def test_expected_parts_counts_requested_formats():
    info = {"requested_formats": [{}, {}]}
    assert expected_parts(info, "mp4", clipped=False) == 2
    assert expected_parts({"requested_formats": None}, "mp4", clipped=False) == 2
    assert expected_parts(info, "mp4", clipped=True) == 1
    assert expected_parts(info, "mp3", clipped=False) == 1


def test_size_guard_stops_big_downloads():
    seen = []
    guard = size_guard(1000, seen.append)
    guard({"status": "downloading", "filename": "a", "total_bytes": 600})
    guard({"status": "finished", "filename": "a", "total_bytes": 600})
    with pytest.raises(DownloadError, match="pesaría más de"):
        guard({"status": "downloading", "filename": "b", "total_bytes": 600})
    assert len(seen) == 2


def test_clip_suffix_for_file_names():
    assert clip_suffix(5, 12) == " (0:05-0:12)"
    assert clip_suffix(None, None) == ""
    assert clip_suffix(60, None) == " (1:00-final)"


# --- validación de opciones extra ----------------------------------------------


@pytest.mark.parametrize(
    "extra,message",
    [
        ({"format": "mp4", "only_music": True}, "solo está disponible para audio"),
        ({"format": "mp3", "only_music": True, "start": 10}, "video completo"),
        ({"format": "m4a", "normalize": True}, "solo están disponibles para MP3"),
        ({"format": "mp3", "fade": True}, "una parte del video"),
        ({"format": "mp4", "split_chapters": True}, "solo está disponible para audio"),
    ],
)
def test_extras_are_validated_in_spanish(extra, message):
    response = client.post("/jobs", json={"url": URL, **extra})
    assert response.status_code == 422
    assert message in response.json()["detail"]


def test_title_and_artist_are_trimmed(settings):
    payload = {"url": URL, "format": "mp3", "title": "  Mi   canción ", "artist": "   "}
    response = client.post("/jobs", json=payload)
    job = Job.fetch(response.json()["id"], connection=queue.get_redis())
    assert job.kwargs["options"]["title"] == "Mi canción"
    assert job.kwargs["options"]["artist"] is None


# --- archivo ya convertido ---------------------------------------------------------


def test_same_request_reuses_the_finished_file(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    first = client.post("/jobs", json={"url": URL, "format": "mp3"}).json()
    job = Job.fetch(first["id"], connection=queue.get_redis())
    path = tmp_path / job.id / f"{VID}.mp3"
    path.parent.mkdir()
    path.write_bytes(b"mp3")
    monkeypatch.setattr(Job, "get_status", lambda self, refresh=True: "finished")
    monkeypatch.setattr(
        Job, "return_value", lambda self, refresh=False: {"title": "t", "filepath": str(path), "file_name": "t.mp3", "size": 3}
    )
    key = filecache.cache_key(VID, "mp3", None, None, None, job.kwargs["options"])
    filecache.remember(key, job.id, 60)

    again = client.post("/jobs", json={"url": URL, "format": "mp3"}).json()
    assert again["id"] == job.id
    assert again["file_name"] == "t.mp3"
    assert again["file_size"] == 3


# --- límites ----------------------------------------------------------------------


def test_ipv6_is_grouped_by_64():
    assert ip_group("2001:db8:1:2:aaaa::1") == ip_group("2001:db8:1:2:bbbb::9")
    assert ip_group("2001:db8:1:2::1") != ip_group("2001:db8:1:3::1")
    assert ip_group("1.2.3.4") == "1.2.3.4"
    assert ip_group("::ffff:1.2.3.4") == "1.2.3.4"
    assert ip_group("no-es-ip") == "no-es-ip"


def test_sliding_window_does_not_count_rejected_requests(fake_redis):
    assert hit(fake_redis, "x", "1.2.3.4", limit=1, window=600) is None
    for _ in range(5):
        assert hit(fake_redis, "x", "1.2.3.4", limit=1, window=600) is not None
    assert fake_redis.zcard("ratelimit:x:1.2.3.4") == 1


def test_limits_endpoint():
    body = client.get("/limits").json()
    assert body["max_upload_mb"] == get_settings().max_upload_mb
    assert [q["id"] for q in body["audio_qualities"]] == ["128", "192"]


# --- archivos propios -----------------------------------------------------------------


def test_upload_rejects_unknown_types(settings):
    files = {"file": ("virus.exe", b"MZ", "application/octet-stream")}
    response = client.post("/uploads", files=files, data={"format": "mp3"})
    assert response.status_code == 422
    assert "tipo de archivo" in response.json()["detail"]


def test_upload_is_saved_with_our_own_name(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    files = {"file": ("../../mi audio.wav", b"RIFF....", "audio/wav")}
    response = client.post("/uploads", files=files, data={"format": "mp3", "quality": "128"})
    assert response.status_code == 202
    job = Job.fetch(response.json()["id"], connection=queue.get_redis())
    assert (tmp_path / job.id / "original.wav").read_bytes() == b"RIFF...."
    assert job.args[:3] == ("original.wav", "mi audio.wav", "mp3")


def test_upload_too_big(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    monkeypatch.setattr(settings, "max_upload_mb", 1)
    files = {"file": ("big.mp3", b"x" * (1024 * 1024 + 1), "audio/mpeg")}
    response = client.post("/uploads", files=files, data={"format": "mp3"})
    assert response.status_code == 413
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_youtube_only_options(settings):
    files = {"file": ("a.mp3", b"x", "audio/mpeg")}
    response = client.post("/uploads", files=files, data={"format": "mp4", "normalize": "true"})
    assert response.status_code == 422
    assert "MP3" in response.json()["detail"]


def test_media_command_is_a_list_without_shell():
    cmd = media.build_command(
        Path("in.wav"), Path("out.mp3"), "mp3", "128", (5.0, 20.0),
        {"duration": 60, "height": None, "audio_codec": "pcm_s16le"},
        title="Hola; rm -rf /", normalize=True, fade=True,
    )
    assert cmd[0] == "ffmpeg"
    assert cmd[cmd.index("-ss") + 1] == "5.000"
    assert cmd[cmd.index("-b:a") + 1] == "128k"
    assert "title=Hola; rm -rf /" in cmd  # viaja como un solo argumento


def test_media_audio_only_cannot_be_mp4():
    with pytest.raises(media.MediaError, match="solo audio"):
        media.build_command(
            Path("in.mp3"), Path("out.mp4"), "mp4", None, None,
            {"duration": 60, "height": None, "audio_codec": "mp3"},
        )


def test_media_m4a_copies_aac():
    cmd = media.build_command(
        Path("in.mp4"), Path("out.m4a"), "m4a", None, None,
        {"duration": 60, "height": 720, "audio_codec": "aac"},
    )
    assert cmd[cmd.index("-c:a") + 1] == "copy"

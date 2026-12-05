"""Límites por IP, limpieza de archivos y trabajos vencidos."""

import os
import time

import pytest
from fastapi.testclient import TestClient

from app.api import info as info_api
from app.config import get_settings
from app.main import app
from app.services.limits import hit
from app.worker.cleanup import cleanup_old_files

client = TestClient(app)

URL = "https://www.youtube.com/watch?v=abc123"
JOB = {"url": URL, "format": "mp3"}


@pytest.fixture
def settings(monkeypatch):
    s = get_settings()
    monkeypatch.setattr(s, "rate_limit_jobs", 100)
    monkeypatch.setattr(s, "rate_limit_info", 100)
    monkeypatch.setattr(s, "max_active_jobs_per_ip", 100)
    return s


# --- contador por ventana ---------------------------------------------------


def test_hit_allows_up_to_limit_then_blocks(fake_redis):
    for _ in range(3):
        assert hit(fake_redis, "x", "1.2.3.4", limit=3, window=600) is None
    wait = hit(fake_redis, "x", "1.2.3.4", limit=3, window=600)
    assert wait is not None and 0 < wait <= 600


def test_hit_counts_each_ip_separately(fake_redis):
    assert hit(fake_redis, "x", "1.1.1.1", limit=1, window=600) is None
    assert hit(fake_redis, "x", "2.2.2.2", limit=1, window=600) is None
    assert hit(fake_redis, "x", "1.1.1.1", limit=1, window=600) is not None


# --- límites en los endpoints ---------------------------------------------


def test_jobs_rate_limit_returns_429_in_spanish(settings, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit_jobs", 2)
    assert client.post("/jobs", json=JOB).status_code == 202
    assert client.post("/jobs", json=JOB).status_code == 202
    response = client.post("/jobs", json=JOB)
    assert response.status_code == 429
    assert "Espera" in response.json()["detail"]
    assert int(response.headers["Retry-After"]) > 0


def test_concurrent_jobs_limit(settings, monkeypatch):
    monkeypatch.setattr(settings, "max_active_jobs_per_ip", 2)
    # Sin worker, los trabajos se quedan en cola: cuentan como "en curso"
    assert client.post("/jobs", json=JOB).status_code == 202
    assert client.post("/jobs", json=JOB).status_code == 202
    response = client.post("/jobs", json=JOB)
    assert response.status_code == 429
    assert "conversiones en curso" in response.json()["detail"]


def test_finished_jobs_free_the_slot(settings, monkeypatch, fake_redis):
    monkeypatch.setattr(settings, "max_active_jobs_per_ip", 1)
    first = client.post("/jobs", json=JOB).json()
    monkeypatch.setattr("app.services.limits._job_status", lambda redis, job_id: "finished")
    assert client.post("/jobs", json=JOB).status_code == 202
    assert first["id"]


def test_info_rate_limit(settings, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit_info", 1)
    monkeypatch.setattr(
        info_api,
        "get_video_info",
        lambda url, max_duration: {
            "id": "abc123",
            "title": "t",
            "max_duration": max_duration,
            "audio_qualities": [],
            "video_qualities": [],
            "default_audio_quality": "192",
        },
    )
    assert client.get("/info", params={"url": URL}).status_code == 200
    assert client.get("/info", params={"url": URL}).status_code == 429


# --- trabajos vencidos ------------------------------------------------------


def test_unknown_job_says_it_expired():
    response = client.get("/jobs/no-existe")
    assert response.status_code == 404
    assert "ya no está disponible" in response.json()["detail"]


# --- limpieza ---------------------------------------------------------------


def test_cleanup_removes_only_expired_dirs(tmp_path):
    old = tmp_path / "viejo"
    new = tmp_path / "nuevo"
    old.mkdir()
    new.mkdir()
    (old / "a.mp3").write_bytes(b"x")
    hace_una_hora = time.time() - 3600
    os.utime(old, (hace_una_hora, hace_una_hora))

    removed = cleanup_old_files(root=tmp_path, ttl_minutes=30)

    assert removed == 1
    assert not old.exists()
    assert new.exists()


def test_cleanup_without_downloads_dir(tmp_path):
    assert cleanup_old_files(root=tmp_path / "no-existe", ttl_minutes=30) == 0

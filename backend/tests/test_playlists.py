"""Listas de reproducción: leer la lista, convertir los videos elegidos y juntar el ZIP."""

import zipfile

import pytest
from fastapi.testclient import TestClient
from rq.job import Job
from yt_dlp import YoutubeDL

from app import queue
from app.config import get_settings
from app.main import app
from app.services import downloader, filecache
from app.services.downloader import DownloadError, get_playlist, playlist_id, summarize_playlist
from app.worker import tasks

client = TestClient(app)

LIST = "PLabcdefghij123"
A, B, C, D = "aaaaaaaaaaa", "bbbbbbbbbbb", "ccccccccccc", "ddddddddddd"
LIST_URL = f"https://www.youtube.com/playlist?list={LIST}"

RAW_LIST = {
    "_type": "playlist",
    "id": LIST,
    "title": "Mis favoritas",
    "channel": "Mi canal",
    "playlist_count": 4,
    "entries": [
        {"id": A, "title": "Primera", "duration": 200},
        {"id": B, "title": "[Private video]", "duration": None},
        {"id": C, "title": "Muy larga", "duration": 99999},
        {"id": D, "title": "Cuarta", "duration": 180.5},
    ],
}


class FakeYDL:
    response: dict | Exception = RAW_LIST
    calls: list[dict] = []

    def __init__(self, opts):
        self.opts = opts
        FakeYDL.calls.append(opts)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    # El de verdad: con remove_private_keys=True borra `entries`
    sanitize_info = staticmethod(YoutubeDL.sanitize_info)

    def extract_info(self, url, download=False):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


@pytest.fixture
def fake_ydl(monkeypatch):
    monkeypatch.setattr(downloader, "YoutubeDL", FakeYDL)
    FakeYDL.response = RAW_LIST
    FakeYDL.calls = []
    return FakeYDL


@pytest.fixture
def settings():
    return get_settings()


# --- enlace ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (LIST_URL, LIST),
        (f"https://www.youtube.com/watch?v={A}&list={LIST}&index=3", LIST),
        (f"https://music.youtube.com/playlist?list={LIST}", LIST),
        (f"https://www.youtube.com/watch?v={A}", None),
        ("https://www.youtube.com/playlist?list=WL", None),  # "Ver más tarde" es privada
        (f"https://example.com/playlist?list={LIST}", None),
        ("https://www.youtube.com/playlist?list=PL<script>x", None),
    ],
)
def test_playlist_id(url, expected):
    assert playlist_id(url) == expected


# --- lista ----------------------------------------------------------------------


def test_summarize_marks_what_cannot_be_converted():
    data = summarize_playlist(RAW_LIST, max_items=25, max_duration=1800)
    assert data["title"] == "Mis favoritas"
    assert data["total"] == 4
    assert not data["truncated"]
    by_id = {item["id"]: item for item in data["items"]}
    assert by_id[A]["available"] and not by_id[A]["too_long"]
    assert not by_id[B]["available"]
    assert by_id[C]["too_long"]
    assert by_id[D]["duration"] == 180
    assert by_id[A]["thumbnail"] == f"https://i.ytimg.com/vi/{A}/mqdefault.jpg"


def test_summarize_cuts_long_lists():
    entries = [{"id": f"{i:011d}", "title": f"Video {i}"} for i in range(4)]
    data = summarize_playlist({"_type": "playlist", "entries": entries, "playlist_count": 40}, 3, 1800)
    assert len(data["items"]) == 3
    assert data["total"] == 40
    assert data["truncated"]


def test_summarize_lists_more_than_can_be_converted():
    # Una lista de 30 con tope de 25 por lote: se muestran las 30 para poder elegir
    entries = [{"id": f"{i:011d}", "title": f"Video {i}"} for i in range(30)]
    raw = {"_type": "playlist", "entries": entries, "playlist_count": 30}
    data = summarize_playlist(raw, max_items=25, max_duration=1800, max_listed=200)
    assert len(data["items"]) == 30
    assert not data["truncated"]
    assert data["max_items"] == 25
    assert data["max_listed"] == 200


def test_summarize_listing_never_below_selection_limit():
    entries = [{"id": f"{i:011d}", "title": f"Video {i}"} for i in range(10)]
    data = summarize_playlist({"entries": entries}, max_items=8, max_duration=1800, max_listed=5)
    assert len(data["items"]) == 8
    assert data["max_listed"] == 8


def test_summarize_skips_entries_without_a_valid_id():
    data = summarize_playlist({"entries": [{"id": "corto", "title": "x"}, None, {"id": A, "title": "ok"}]}, 25, 1800)
    assert [item["id"] for item in data["items"]] == [A]


def test_fetch_asks_one_more_than_the_listing_and_caches(fake_ydl):
    get_playlist(LIST, 25, 1800, 200)
    get_playlist(LIST, 25, 1800, 200)
    assert len(fake_ydl.calls) == 1
    assert fake_ydl.calls[0]["playlistend"] == 201
    assert "noplaylist" not in fake_ydl.calls[0]


def test_playlist_keeps_its_videos(fake_ydl):
    # Antes la lista llegaba con título y canal pero sin videos ("0 de 0 seleccionados")
    data = get_playlist(LIST, 25, 1800, 200)
    assert [item["id"] for item in data["items"]] == [A, B, C, D]
    assert data["title"] == "Mis favoritas"
    assert data["channel"] == "Mi canal"


def test_playlist_without_videos_is_an_error(fake_ydl):
    fake_ydl.response = {**RAW_LIST, "entries": []}
    with pytest.raises(DownloadError, match="No pudimos leer los videos"):
        get_playlist(LIST, 25, 1800, 200)


def test_mixes_are_rejected(fake_ydl):
    with pytest.raises(DownloadError, match="Mix"):
        get_playlist("RDabcdefghijkl", 25, 1800)
    assert fake_ydl.calls == []


def test_playlist_endpoint(fake_ydl):
    response = client.get("/playlist", params={"url": f"https://www.youtube.com/watch?v={A}&list={LIST}"})
    assert response.status_code == 200
    body = response.json()
    assert body["max_items"] == get_settings().max_playlist_items
    assert body["max_listed"] == get_settings().max_playlist_listing
    assert [item["id"] for item in body["items"]] == [A, B, C, D]


def test_playlist_endpoint_without_list(fake_ydl):
    response = client.get("/playlist", params={"url": f"https://www.youtube.com/watch?v={A}"})
    assert response.status_code == 422
    assert response.json()["detail"] == "Este enlace no tiene una lista de reproducción."


def test_single_video_info_still_rejects_playlists():
    with pytest.raises(DownloadError, match="lista de reproducción"):
        downloader._check_info({"_type": "playlist"})


# --- lote -----------------------------------------------------------------------


def _create(**extra):
    payload = {"list_id": LIST, "video_ids": [A, D], "format": "mp3"} | extra
    return client.post("/batches", json=payload)


def test_batch_enqueues_one_job_per_video(fake_ydl, settings):
    response = _create(quality="192", normalize=True)
    assert response.status_code == 202
    body = response.json()
    assert body["title"] == "Mis favoritas"
    assert [item["video_id"] for item in body["items"]] == [A, D]
    assert all(item["job"]["status"] == "queued" for item in body["items"])

    batch_queue = queue.get_batch_queue()
    assert batch_queue.count == 2
    job = Job.fetch(body["items"][0]["job"]["id"], connection=queue.get_redis())
    assert job.origin == settings.batch_queue_name
    assert job.args[:5] == (f"https://www.youtube.com/watch?v={A}", "mp3", "192", None, None)
    assert job.kwargs["options"]["normalize"] is True
    assert job.kwargs["options"]["only_music"] is False

    again = client.get(f"/batches/{body['id']}").json()
    assert again["items"][1]["title"] == "Cuarta"


def test_batch_counts_as_one_active_conversion(fake_ydl, settings, monkeypatch):
    monkeypatch.setattr(settings, "max_active_jobs_per_ip", 1)
    monkeypatch.setattr(settings, "rate_limit_batches", 10)
    assert _create().status_code == 202
    second = _create()
    assert second.status_code == 429


def test_batch_rejects_videos_outside_the_list(fake_ydl):
    response = _create(video_ids=[A, "zzzzzzzzzzz"])
    assert response.status_code == 422
    assert "ya no está en la lista" in response.json()["detail"]


@pytest.mark.parametrize(("vid", "word"), [(B, "no está disponible"), (C, "dura demasiado")])
def test_batch_rejects_unusable_videos(fake_ydl, vid, word):
    response = _create(video_ids=[vid])
    assert response.status_code == 422
    assert word in response.json()["detail"]


def test_batch_validates_options_like_a_single_video(fake_ydl):
    response = _create(format="mp4", normalize=True)
    assert response.status_code == 422
    assert response.json()["detail"] == "Los ajustes de sonido solo están disponibles para MP3."


def test_batch_rejects_bad_ids_and_too_many(fake_ydl, settings, monkeypatch):
    assert _create(video_ids=["../../etc"]).status_code == 422
    assert _create(video_ids=[]).status_code == 422
    monkeypatch.setattr(settings, "max_playlist_items", 1)
    response = _create()
    assert response.status_code == 422
    assert "hasta 1 videos" in response.json()["detail"]


def test_batch_accepts_videos_past_the_selection_limit(fake_ydl, settings, monkeypatch):
    # Con tope de 1 por lote se puede elegir el cuarto video, no solo el primero
    monkeypatch.setattr(settings, "max_playlist_items", 1)
    response = _create(video_ids=[D])
    assert response.status_code == 202
    assert [item["video_id"] for item in response.json()["items"]] == [D]


def test_batch_ignores_single_video_extras(fake_ydl):
    # Recorte, etiquetas y "Solo la canción" no existen para listas: se ignoran
    response = _create(start=10, only_music=True, title="x")
    assert response.status_code == 202
    job = Job.fetch(response.json()["items"][0]["job"]["id"], connection=queue.get_redis())
    assert job.args[3] is None and job.kwargs["options"]["title"] is None


def test_batch_reuses_finished_files(fake_ydl, settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    first = _create(video_ids=[A]).json()
    job_id = first["items"][0]["job"]["id"]
    key = filecache.cache_key(A, "mp3", None, None, None, {"title": None, "artist": None, "only_music": False, "normalize": False, "fade": False, "split_chapters": False})
    filecache.remember(key, job_id, 60)
    monkeypatch.setattr(settings, "max_active_jobs_per_ip", 5)

    second = _create(video_ids=[A]).json()
    assert second["items"][0]["job"]["id"] == job_id
    assert queue.get_batch_queue().count == 1


def test_unknown_batch_is_404():
    assert client.get("/batches/" + "0" * 32).status_code == 404
    assert client.get("/batches/no-es-un-id").status_code == 404


# --- ZIP ------------------------------------------------------------------------


def _finished(monkeypatch, results: dict[str, dict | None]):
    """Simula el estado de los trabajos: None = sigue en curso."""
    monkeypatch.setattr(
        Job, "get_status", lambda self, refresh=True: "finished" if results.get(self.id) else "started"
    )
    monkeypatch.setattr(Job, "return_value", lambda self, refresh=False: results.get(self.id))


def test_zip_waits_until_every_video_ends(fake_ydl, monkeypatch):
    body = _create().json()
    first, second = (item["job"]["id"] for item in body["items"])
    _finished(monkeypatch, {first: {"title": "x"}, second: None})
    response = client.post(f"/batches/{body['id']}/zip")
    assert response.status_code == 409
    assert response.json()["detail"] == "Espera a que terminen todos los videos para armar el ZIP."


def test_zip_is_enqueued_once(fake_ydl, monkeypatch):
    body = _create().json()
    ids = [item["job"]["id"] for item in body["items"]]
    _finished(monkeypatch, {i: {"title": "x"} for i in ids})
    first = client.post(f"/batches/{body['id']}/zip").json()
    second = client.post(f"/batches/{body['id']}/zip").json()
    assert first["zip"]["id"] == second["zip"]["id"]
    zip_job = Job.fetch(first["zip"]["id"], connection=queue.get_redis())
    assert zip_job.origin == get_settings().queue_name
    assert zip_job.args == (ids, "Mis favoritas", "Mis favoritas.zip")


class FakeJob:
    def __init__(self, job_id="zipjob"):
        self.id = job_id
        self.meta = {}

    def save_meta(self):
        pass


def test_zip_batch_task_joins_files_in_order(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    files = {}
    for job_id, name in [("j1", "Canción.mp3"), ("j2", "Canción.mp3"), ("j3", "Fuera.mp3")]:
        folder = tmp_path / job_id
        folder.mkdir()
        (folder / name).write_bytes(job_id.encode())
        files[job_id] = {"title": name, "filepath": str(folder / name), "file_name": name}
    outside = tmp_path.parent / "secreto.txt"
    outside.write_text("no")
    files["j3"]["filepath"] = str(outside)  # fuera de DOWNLOADS_DIR: se salta

    for job_id in files:
        Job.create(lambda: None, id=job_id, connection=queue.get_redis()).save()
    _finished(monkeypatch, files)
    monkeypatch.setattr(tasks, "get_current_job", lambda: FakeJob())

    result = tasks.zip_batch(["j1", "j2", "j3", "no-existe"], "Mis favoritas", "Mis favoritas.zip")
    assert result["file_name"] == "Mis favoritas.zip"
    with zipfile.ZipFile(result["filepath"]) as zf:
        assert zf.namelist() == ["01 - Canción.mp3", "02 - Canción.mp3"]


def test_zip_batch_task_fails_kindly_when_files_expired(settings, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "downloads_dir", tmp_path)
    fake = FakeJob()
    monkeypatch.setattr(tasks, "get_current_job", lambda: fake)
    with pytest.raises(DownloadError):
        tasks.zip_batch(["no-existe"], "Lista", "Lista.zip")
    assert fake.meta["error"] == tasks.LIST_EXPIRED


def test_limits_include_max_playlist_items():
    assert client.get("/limits").json()["max_playlist_items"] == get_settings().max_playlist_items

import fakeredis
import pytest

from app import queue


@pytest.fixture(autouse=True)
def fake_redis(monkeypatch):
    """Todas las pruebas usan un Redis en memoria, nuevo en cada prueba."""
    server = fakeredis.FakeRedis()
    monkeypatch.setattr(queue, "get_redis", lambda: server)
    return server

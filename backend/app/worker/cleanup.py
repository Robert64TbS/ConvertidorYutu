"""Borra las carpetas de trabajos más antiguas que FILE_TTL_MINUTES.

Uso:
  python -m app.worker.cleanup          # una sola pasada
  python -m app.worker.cleanup --loop   # cada CLEANUP_INTERVAL_MINUTES (servicio `cleaner`)
"""

import shutil
import sys
import time
from pathlib import Path

from app.config import get_settings


def cleanup_old_files(root: Path | None = None, ttl_minutes: int | None = None) -> int:
    settings = get_settings()
    root = root or settings.downloads_dir
    ttl_minutes = settings.file_ttl_minutes if ttl_minutes is None else ttl_minutes
    if not root.exists():
        return 0

    limit = time.time() - ttl_minutes * 60
    removed = 0
    for job_dir in root.iterdir():
        if job_dir.is_dir() and job_dir.stat().st_mtime < limit:
            shutil.rmtree(job_dir, ignore_errors=True)
            removed += 1
    return removed


def run_forever() -> None:
    interval = get_settings().cleanup_interval_minutes * 60
    print(f"Limpieza activa: cada {interval // 60} min", flush=True)
    while True:
        try:
            removed = cleanup_old_files()
            if removed:
                print(f"Carpetas eliminadas: {removed}", flush=True)
        except Exception as exc:  # un fallo puntual no debe detener la limpieza
            print(f"Error en la limpieza: {exc}", flush=True)
        time.sleep(interval)


if __name__ == "__main__":
    if "--loop" in sys.argv:
        run_forever()
    else:
        print(f"Carpetas eliminadas: {cleanup_old_files()}")

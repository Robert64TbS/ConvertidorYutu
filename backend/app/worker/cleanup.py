"""Borra las carpetas de trabajos más antiguas que FILE_TTL_MINUTES.

Uso: python -m app.worker.cleanup
(pendiente: programarlo con rq-scheduler o un cron; ver PENDIENTES.md)
"""

import shutil
import time

from app.config import get_settings


def cleanup_old_files() -> int:
    settings = get_settings()
    root = settings.downloads_dir
    if not root.exists():
        return 0

    limit = time.time() - settings.file_ttl_minutes * 60
    removed = 0
    for job_dir in root.iterdir():
        if job_dir.is_dir() and job_dir.stat().st_mtime < limit:
            shutil.rmtree(job_dir, ignore_errors=True)
            removed += 1
    return removed


if __name__ == "__main__":
    print(f"Carpetas eliminadas: {cleanup_old_files()}")

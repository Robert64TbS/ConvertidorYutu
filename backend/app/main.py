from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from rq import Worker

from app import queue
from app.api import batches, info, jobs, limits, uploads
from app.config import get_settings
from app.logs import setup_logging

setup_logging()
settings = get_settings()

app = FastAPI(title="Convertidor YouTube", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(info.router)
app.include_router(jobs.router)
app.include_router(uploads.router)
app.include_router(limits.router)
app.include_router(batches.router)


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    """La interfaz muestra `detail` tal cual: se manda un solo mensaje en español."""
    errors = exc.errors()
    message = errors[0].get("msg", "") if errors else ""
    if message.startswith("Value error, "):
        detail = message.removeprefix("Value error, ")
    else:
        detail = "Revisa los datos enviados e inténtalo de nuevo."
    return JSONResponse(status_code=422, content={"detail": detail})


@app.get("/health", tags=["health"])
def health() -> JSONResponse:
    """Redis responde y hay al menos un worker escuchando la cola."""
    redis = queue.get_redis()
    try:
        redis.ping()
        workers = Worker.count(connection=redis)
    except Exception:
        return JSONResponse(status_code=503, content={"status": "error", "redis": False, "workers": 0})
    status = "ok" if workers else "degraded"
    return JSONResponse(content={"status": status, "redis": True, "workers": workers})

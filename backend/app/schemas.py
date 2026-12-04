from enum import Enum

from pydantic import BaseModel, HttpUrl


class OutputFormat(str, Enum):
    mp3 = "mp3"
    mp4 = "mp4"


class JobStatus(str, Enum):
    queued = "queued"
    started = "started"
    finished = "finished"
    failed = "failed"


class JobCreate(BaseModel):
    url: HttpUrl
    format: OutputFormat


class JobRead(BaseModel):
    id: str
    status: JobStatus
    progress: float | None = None
    title: str | None = None
    error: str | None = None
    download_url: str | None = None

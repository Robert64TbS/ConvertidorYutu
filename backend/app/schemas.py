from enum import Enum

from pydantic import BaseModel, Field, HttpUrl, model_validator

from app.services.quality import AUDIO_QUALITIES, VIDEO_QUALITIES


class OutputFormat(str, Enum):
    mp3 = "mp3"
    mp4 = "mp4"


class JobStatus(str, Enum):
    queued = "queued"
    started = "started"
    finished = "finished"
    failed = "failed"


class JobStage(str, Enum):
    queued = "queued"
    downloading = "downloading"
    converting = "converting"
    finished = "finished"
    failed = "failed"


class QualityOption(BaseModel):
    id: str
    label: str
    detail: str


class VideoInfo(BaseModel):
    id: str
    title: str
    channel: str | None = None
    duration: int | None = None
    thumbnail: str | None = None
    too_long: bool = False
    max_duration: int
    audio_qualities: list[QualityOption]
    video_qualities: list[QualityOption]
    default_audio_quality: str
    default_video_quality: str | None = None


MIN_CLIP_SECONDS = 1


class JobCreate(BaseModel):
    url: HttpUrl
    format: OutputFormat
    quality: str | None = None
    # Recorte opcional, en segundos desde el inicio del video
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def check_quality(self) -> "JobCreate":
        if self.quality is None:
            return self
        allowed = AUDIO_QUALITIES if self.format is OutputFormat.mp3 else VIDEO_QUALITIES
        if self.quality not in allowed:
            raise ValueError(f"Calidad no válida para {self.format.value}.")
        return self

    @model_validator(mode="after")
    def check_range(self) -> "JobCreate":
        start = self.start or 0
        if self.end is not None and self.end - start < MIN_CLIP_SECONDS:
            raise ValueError("El final del fragmento debe ir después del inicio.")
        return self


class JobRead(BaseModel):
    id: str
    status: JobStatus
    stage: JobStage
    progress: float | None = None
    title: str | None = None
    error: str | None = None
    download_url: str | None = None

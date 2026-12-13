from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, HttpUrl, model_validator

from app.services.quality import AUDIO_QUALITIES, VIDEO_QUALITIES


class OutputFormat(str, Enum):
    mp3 = "mp3"
    m4a = "m4a"  # audio original de YouTube, sin recodificar
    mp4 = "mp4"


AUDIO_FORMATS = {OutputFormat.mp3, OutputFormat.m4a}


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


class Chapter(BaseModel):
    title: str
    start: int
    end: int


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
    chapters: list[Chapter] = []
    # Licencia que informa YouTube; creative_commons=True si permite reutilizarse
    license: str | None = None
    creative_commons: bool = False
    # True si SponsorBlock tiene marcadas las partes sin música (habilita "Solo la canción")
    has_music_marks: bool = False


class Limits(BaseModel):
    """Límites públicos que la interfaz necesita conocer de antemano."""

    max_duration: int
    max_upload_mb: int
    file_ttl_minutes: int
    audio_qualities: list[QualityOption]
    video_qualities: list[QualityOption]
    default_audio_quality: str
    default_video_quality: str


MIN_CLIP_SECONDS = 1


class ConvertOptions(BaseModel):
    """Opciones comunes a un enlace de YouTube y a un archivo subido."""

    format: OutputFormat
    quality: str | None = None
    # Recorte opcional, en segundos desde el inicio del video
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, gt=0)
    # Etiquetas del audio (y nombre del archivo), si la persona las editó
    title: str | None = Field(default=None, max_length=200)
    artist: str | None = Field(default=None, max_length=200)
    # Quitar intros y charlas sin música (SponsorBlock). Solo audio y video completo.
    only_music: bool = False
    # Volumen parejo (loudnorm). Solo MP3.
    normalize: bool = False
    # Entrada y salida suaves de 1 s. Solo MP3 con recorte.
    fade: bool = False
    # Un archivo por capítulo, en un ZIP. Solo audio y video completo.
    split_chapters: bool = False

    @property
    def clipped(self) -> bool:
        return self.start is not None or self.end is not None

    @model_validator(mode="after")
    def check_quality(self) -> "ConvertOptions":
        if self.quality is None:
            return self
        if self.format is OutputFormat.m4a:
            raise ValueError("El audio original (M4A) no tiene calidades para elegir.")
        allowed = AUDIO_QUALITIES if self.format is OutputFormat.mp3 else VIDEO_QUALITIES
        if self.quality not in allowed:
            raise ValueError(f"Calidad no válida para {self.format.value}.")
        return self

    @model_validator(mode="after")
    def check_range(self) -> "ConvertOptions":
        start = self.start or 0
        if self.end is not None and self.end - start < MIN_CLIP_SECONDS:
            raise ValueError("El final del fragmento debe ir después del inicio.")
        return self

    @model_validator(mode="after")
    def check_extras(self) -> "ConvertOptions":
        audio = self.format in AUDIO_FORMATS
        if (self.only_music or self.split_chapters) and not audio:
            raise ValueError("Esta opción solo está disponible para audio.")
        if (self.only_music or self.split_chapters) and self.clipped:
            raise ValueError("Esta opción solo funciona con el video completo.")
        if (self.normalize or self.fade) and self.format is not OutputFormat.mp3:
            raise ValueError("Los ajustes de sonido solo están disponibles para MP3.")
        if self.fade and not self.clipped:
            raise ValueError("La entrada y salida suaves solo se aplican a una parte del video.")
        for name in ("title", "artist"):
            value = getattr(self, name)
            if value is not None:
                value = " ".join(value.split())
                setattr(self, name, value or None)
        return self

    def extras(self) -> dict:
        """Lo que no es formato, calidad ni recorte, para pasarlo al worker."""
        return self.model_dump(
            include={"title", "artist", "only_music", "normalize", "fade", "split_chapters"},
        )


class JobCreate(ConvertOptions):
    url: HttpUrl


class JobRead(BaseModel):
    id: str
    status: JobStatus
    stage: JobStage
    progress: float | None = None
    title: str | None = None
    error: str | None = None
    download_url: str | None = None
    # Solo cuando está listo
    file_name: str | None = None
    file_size: int | None = None
    expires_at: datetime | None = None

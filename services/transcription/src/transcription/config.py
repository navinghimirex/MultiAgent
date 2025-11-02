from __future__ import annotations

from functools import cached_property

from pydantic import BaseModel, BaseSettings, Field


class Settings(BaseSettings):
    """Configuration shared across the transcription service."""

    host: str = Field("0.0.0.0", description="Bind address for the ASGI server.")
    port: int = Field(8000, ge=1, le=65535, description="HTTP port.")
    model_name: str = Field("base.en", description="Whisper model size.")
    compute_type: str = Field("int8", description="Compute type for faster-whisper.")
    window_ms: int = Field(2_000, ge=200, le=10_000, description="Audio window for batch inference.")
    simulate_if_unavailable: bool = Field(
        True,
        description="Fallback to simulated transcription when faster-whisper is unavailable.",
    )

    class Config:
        env_prefix = "TRANSCRIPTION_"

class TranscriptEvent(BaseModel):
    """Single transcript line broadcast to subscribers."""

    text: str
    confidence: float
    start: float
    end: float
    speaker: str | None = None

    def sse_payload(self) -> str:
        return self.model_dump_json()

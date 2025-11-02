from __future__ import annotations

from functools import cached_property

from pydantic import BaseModel, BaseSettings, Field, ValidationError


class Settings(BaseSettings):
    """Runtime configuration for the capture service."""

    device_name: str = Field(
        "",
        description="Bluetooth microphone name to connect to via bluetoothctl.",
    )
    sample_rate: int = Field(
        16_000,
        ge=8_000,
        le=96_000,
        description="Audio sample rate in hertz.",
    )
    frame_ms: int = Field(
        40,
        ge=10,
        le=1_000,
        description="Frame duration in milliseconds.",
    )
    endpoint: str = Field(
        "ws://localhost:8765/audio",
        description="WebSocket endpoint for the transcription service.",
    )
    reconnect_delay: float = Field(
        3.0,
        ge=0.1,
        le=60.0,
        description="Seconds to wait before retrying disconnected streams.",
    )

    class Config:
        env_prefix = "PI_CAPTURE_"

    @cached_property
    def frame_samples(self) -> int:
        """Return number of samples per frame."""
        return int(self.sample_rate * (self.frame_ms / 1000))

    @cached_property
    def frame_size_bytes(self) -> int:
        """Number of bytes in each 16-bit mono frame."""
        return self.frame_samples * 2

    def validate(self) -> None:
        """Raise ValidationError if configuration is not coherent."""
        if self.device_name and len(self.device_name) < 3:
            raise ValidationError(
                [{"loc": ("device_name",), "msg": "device name too short", "type": "value_error"}],
                Settings,
            )


class Frame(BaseModel):
    """PCM frame metadata used across the service."""

    sequence: int
    timestamp: float
    payload: bytes

    model_config = {"frozen": True}

    def as_dict(self) -> dict[str, str]:
        """Convert to serialisable dict for JSON logging."""
        return {
            "sequence": str(self.sequence),
            "timestamp": f"{self.timestamp:.6f}",
            "payload_bytes": str(len(self.payload)),
        }

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from typing import Iterable, List, Optional

import numpy as np
from loguru import logger

from .config import Settings, TranscriptEvent

try:  # pragma: no cover - import guard
    from faster_whisper import WhisperModel  # type: ignore
except Exception:  # pragma: no cover - environment dependent
    WhisperModel = None  # type: ignore


@dataclass
class TranscriptSegment:
    text: str
    start: float
    end: float
    confidence: float


class SimulatedEngine:
    """Fallback engine that generates transcripts based on RMS energy."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._buffer = bytearray()
        self._sample_rate = 16_000
        self._min_bytes = self._sample_rate * self.settings.window_ms // 1000 * 2
        self._sequence = 0

    def create_session(self, sample_rate: int) -> "SimulatedSession":
        self._sample_rate = sample_rate
        self._min_bytes = self._sample_rate * self.settings.window_ms // 1000 * 2
        return SimulatedSession(self)

    def process_bytes(self, data: bytes) -> List[TranscriptEvent]:
        self._buffer.extend(data)
        if len(self._buffer) < self._min_bytes:
            return []
        pcm = np.frombuffer(self._buffer, dtype="<i2").astype(np.float32) / 32767.0
        rms = float(np.sqrt(np.mean(np.square(pcm))) or 1e-9)
        text = f"RMS={rms:.3f}"
        duration = len(pcm) / self._sample_rate
        event = TranscriptEvent(
            text=text,
            confidence=min(1.0, rms * 10),
            start=self._sequence * duration,
            end=(self._sequence + 1) * duration,
        )
        self._sequence += 1
        self._buffer.clear()
        return [event]


class SimulatedSession:
    def __init__(self, engine: SimulatedEngine) -> None:
        self._engine = engine

    async def feed(self, data: bytes) -> List[TranscriptEvent]:
        await asyncio.sleep(0)
        return self._engine.process_bytes(data)


class WhisperEngine:  # pragma: no cover - requires heavy dependency at runtime
    def __init__(self, settings: Settings) -> None:
        if WhisperModel is None:
            raise RuntimeError("faster-whisper is not installed.")
        self.settings = settings
        self._model = WhisperModel(settings.model_name, compute_type=settings.compute_type)

    def create_session(self, sample_rate: int) -> "WhisperSession":
        return WhisperSession(self._model, sample_rate, self.settings.window_ms)


class WhisperSession:  # pragma: no cover - requires heavy dependency
    def __init__(self, model, sample_rate: int, window_ms: int) -> None:
        self._model = model
        self._sample_rate = sample_rate
        self._buffer = bytearray()
        self._min_bytes = sample_rate * window_ms // 1000 * 2

    async def feed(self, data: bytes) -> List[TranscriptEvent]:
        await asyncio.sleep(0)
        self._buffer.extend(data)
        if len(self._buffer) < self._min_bytes:
            return []
        pcm = np.frombuffer(self._buffer, dtype="<i2").astype(np.float32) / 32767.0
        segments, _info = self._model.transcribe(pcm, language=None)
        events = [
            TranscriptEvent(
                text=segment.text.strip(),
                confidence=getattr(segment, "confidence", 0.7),
                start=float(getattr(segment, "start", 0.0)),
                end=float(getattr(segment, "end", 0.0)),
            )
            for segment in segments
        ]
        self._buffer.clear()
        return events


def build_engine(settings: Settings) -> SimulatedEngine | WhisperEngine:
    if WhisperModel is None and not settings.simulate_if_unavailable:
        raise RuntimeError("faster-whisper is unavailable and simulation is disabled.")
    if WhisperModel is None:
        logger.warning("Using simulated transcription engine.")
        return SimulatedEngine(settings)
    return WhisperEngine(settings)

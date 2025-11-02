from __future__ import annotations

import asyncio
import time
from typing import AsyncIterator, Callable, Optional

import numpy as np
import sounddevice as sd
from loguru import logger

from .config import Frame, Settings


class AudioChunker:
    """Capture PCM frames using sounddevice with backpressure-aware queue."""

    def __init__(
        self,
        settings: Settings,
        stream_factory: Callable[..., sd.InputStream] | None = None,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self.settings = settings
        self._stream_factory = stream_factory or sd.InputStream
        self._monotonic = monotonic
        self._queue: asyncio.Queue[Frame] = asyncio.Queue(maxsize=10)
        self._stop_event = asyncio.Event()
        self._sequence = 0

    def _callback(self, indata, frames, time_info, status) -> None:  # pragma: no cover - sounddevice
        if status:
            logger.warning("Sounddevice status: %s", status)
        timestamp = time_info.get("input_buffer_adc_time") or self._monotonic()
        mono = np.mean(indata, axis=1) if indata.ndim > 1 else indata.reshape(-1)
        pcm = np.clip(mono, -1.0, 1.0)
        payload = (pcm * 32767).astype("<i2").tobytes()
        frame = Frame(sequence=self._sequence, timestamp=timestamp, payload=payload)
        self._sequence += 1
        try:
            self._queue.put_nowait(frame)
        except asyncio.QueueFull:
            dropped = self._queue.get_nowait()
            logger.warning("Dropping frame %s due to backpressure", dropped.sequence)
            self._queue.put_nowait(frame)

    async def frames(self) -> AsyncIterator[Frame]:
        """Yield PCM frames until stop() is called."""
        self._stop_event.clear()
        logger.info("Opening sounddevice stream at %s Hz.", self.settings.sample_rate)
        with self._stream_factory(  # pragma: no branch
            samplerate=self.settings.sample_rate,
            channels=1,
            dtype="float32",
            blocksize=self.settings.frame_samples,
            callback=self._callback,
        ):
            while not self._stop_event.is_set():
                frame = await self._queue.get()
                yield frame

    def stop(self) -> None:
        self._stop_event.set()


async def generate_synthetic_frames(
    settings: Settings,
    duration_seconds: float,
    frequency: float = 440.0,
) -> AsyncIterator[Frame]:
    """Produce deterministic audio frames (used by tests and dry-runs)."""
    total_samples = int(settings.sample_rate * duration_seconds)
    t = np.arange(total_samples) / settings.sample_rate
    signal = 0.2 * np.sin(2 * np.pi * frequency * t)
    frame_length = settings.frame_samples
    seq = 0
    for start in range(0, len(signal), frame_length):
        chunk = signal[start : start + frame_length]
        if len(chunk) < frame_length:
            padding = np.zeros(frame_length - len(chunk))
            chunk = np.concatenate([chunk, padding])
        payload = (chunk * 32767).astype("<i2").tobytes()
        yield Frame(sequence=seq, timestamp=float(start) / settings.sample_rate, payload=payload)
        seq += 1
        await asyncio.sleep(settings.frame_ms / 1000)

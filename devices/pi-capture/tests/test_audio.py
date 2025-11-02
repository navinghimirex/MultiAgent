import asyncio

import numpy as np
import pytest

from pi_capture.audio import AudioChunker, generate_synthetic_frames
from pi_capture.config import Settings


@pytest.mark.asyncio
async def test_generate_synthetic_frames_length():
    settings = Settings(frame_ms=20, sample_rate=16000)
    frames = []
    async for frame in generate_synthetic_frames(settings, duration_seconds=0.1, frequency=1000):
        frames.append(frame)
    assert len(frames) > 0
    assert all(len(frame.payload) == settings.frame_size_bytes for frame in frames)


@pytest.mark.asyncio
async def test_audio_chunker_consume(monkeypatch):
    settings = Settings(frame_ms=40, sample_rate=16000)
    produced = []

    class FakeStream:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]

        def __enter__(self):
            data = np.zeros((settings.frame_samples, 1), dtype=np.float32)
            self.callback(data, settings.frame_samples, {"input_buffer_adc_time": 1.0}, None)
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    chunker = AudioChunker(settings, stream_factory=lambda **kwargs: FakeStream(**kwargs), monotonic=lambda: 2.0)
    agen = chunker.frames()
    frame = await asyncio.wait_for(agen.__anext__(), timeout=0.2)
    produced.append(frame)
    assert produced[0].sequence == 0
    assert produced[0].timestamp == 1.0
    assert len(produced[0].payload) == settings.frame_size_bytes
    chunker.stop()
    with pytest.raises(StopAsyncIteration):
        await agen.__anext__()

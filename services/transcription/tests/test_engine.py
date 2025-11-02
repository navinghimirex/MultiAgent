import asyncio

import numpy as np
import pytest

from transcription.config import Settings
from transcription.engine import SimulatedEngine, build_engine


@pytest.mark.asyncio
async def test_simulated_engine_generates_events():
    settings = Settings(window_ms=20)
    engine = build_engine(settings)
    assert isinstance(engine, SimulatedEngine)
    session = engine.create_session(sample_rate=16000)
    small_chunk = (np.zeros(1000, dtype="<i2")).tobytes()
    assert await session.feed(small_chunk) == []
    chunk = (np.ones(3200, dtype="<i2")).tobytes()
    events = await session.feed(chunk)
    assert len(events) == 1
    assert events[0].text.startswith("RMS=")
    assert events[0].confidence <= 1.0


def test_build_engine_respects_simulation_flag(monkeypatch):
    settings = Settings(simulate_if_unavailable=False)
    with pytest.raises(RuntimeError):
        build_engine(settings)

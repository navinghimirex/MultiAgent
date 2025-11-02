from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from loguru import logger

from .audio import AudioChunker
from .bluetooth import BluetoothManager, ensure_bluetooth_ready
from .config import Settings
from .transport import AudioWebSocketClient


@asynccontextmanager
async def _frame_source(settings: Settings, chunker: AudioChunker):
    frame_iter = chunker.frames()
    try:
        yield frame_iter
    finally:
        chunker.stop()


async def run(settings: Settings | None = None) -> None:
    """Entrypoint orchestrating bluetooth prep, capture, and transport."""
    settings = settings or Settings()
    settings.validate()
    if settings.device_name:
        ensure_bluetooth_ready(BluetoothManager(settings.device_name))
    chunker = AudioChunker(settings)
    client = AudioWebSocketClient(settings)
    async with _frame_source(settings, chunker) as frames:
        await client.stream(frames)


def run_service() -> None:
    """Synchronous wrapper for CLI usage."""
    logger.add(lambda msg: print(msg, end=""))
    asyncio.run(run())

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncIterator, Set

from loguru import logger

from .config import TranscriptEvent


class TranscriptBroker:
    """In-memory pub/sub for distributing transcript events."""

    def __init__(self) -> None:
        self._subscribers: Set[asyncio.Queue[TranscriptEvent]] = set()
        self._history: list[TranscriptEvent] = []

    def publish(self, event: TranscriptEvent) -> None:
        self._history.append(event)
        if not self._subscribers:
            logger.debug("Dropping event %s because no subscribers are connected.", event.text)
            return
        for queue in list(self._subscribers):
            queue.put_nowait(event)

    def last_event(self) -> TranscriptEvent | None:
        return self._history[-1] if self._history else None

    @asynccontextmanager
    async def subscribe(self) -> AsyncIterator[asyncio.Queue[TranscriptEvent]]:
        queue: asyncio.Queue[TranscriptEvent] = asyncio.Queue()
        self._subscribers.add(queue)
        try:
            yield queue
        finally:
            self._subscribers.remove(queue)

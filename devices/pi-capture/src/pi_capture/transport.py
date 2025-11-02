from __future__ import annotations

import asyncio
import json
from typing import AsyncIterator, Callable

from loguru import logger
from websockets import ConnectionClosed, WebSocketClientProtocol, connect

from .config import Frame, Settings


class AudioWebSocketClient:
    """Handles WebSocket connections with automatic reconnection."""

    def __init__(
        self,
        settings: Settings,
        connector: Callable[..., AsyncIterator[WebSocketClientProtocol]] | None = None,
        sleep: Callable[[float], asyncio.Future] | None = None,
    ) -> None:
        self.settings = settings
        self._connector = connector or connect
        self._sleep = sleep or asyncio.sleep

    async def _send_stream(
        self,
        ws: WebSocketClientProtocol,
        frames: AsyncIterator[Frame],
    ) -> None:
        await ws.send(json.dumps({"type": "handshake", "sample_rate": self.settings.sample_rate}))
        async for frame in frames:
            await ws.send(frame.payload)

    async def stream(self, frames: AsyncIterator[Frame]) -> None:
        delay = self.settings.reconnect_delay
        while True:
            try:
                async with self._connector(self.settings.endpoint) as websocket:
                    logger.info("Connected to %s", self.settings.endpoint)
                    await self._send_stream(websocket, frames)
                    return
            except (ConnectionClosed, OSError) as error:
                logger.error("WebSocket issue %s. Retrying in %.1fs", error, delay)
                await self._sleep(delay)

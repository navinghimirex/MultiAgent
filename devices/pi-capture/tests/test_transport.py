import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, List

import pytest

from pi_capture.config import Frame, Settings
from pi_capture.transport import AudioWebSocketClient


@dataclass
class FakeWebSocket:
    sent: List[bytes]

    async def send(self, payload):
        self.sent.append(payload)


class FakeConnector:
    def __init__(self):
        self.calls = 0
        self.websocket = FakeWebSocket(sent=[])

    async def __call__(self, endpoint):
        self.calls += 1
        if self.calls == 1:
            return self
        return self

    async def __aenter__(self):
        return self.websocket

    async def __aexit__(self, exc_type, exc, tb):
        return False


@pytest.mark.asyncio
async def test_audio_websocket_client_streams_payloads():
    settings = Settings(endpoint="ws://service.test/audio")
    connector = FakeConnector()
    client = AudioWebSocketClient(settings, connector=lambda endpoint: connector)

    async def frames() -> AsyncIterator[Frame]:
        yield Frame(sequence=0, timestamp=0.0, payload=b"frame")

    await client.stream(frames())
    assert connector.websocket.sent[0].startswith(b"{")
    assert connector.websocket.sent[1] == b"frame"


@pytest.mark.asyncio
async def test_audio_websocket_client_retries(monkeypatch):
    settings = Settings(endpoint="ws://service.test/audio", reconnect_delay=0.01)
    attempts = 0

    class BoomConnector:
        async def __call__(self, endpoint):
            nonlocal attempts
            attempts += 1
            if attempts < 2:
                raise OSError("fail")
            return FakeConnector()

    client = AudioWebSocketClient(settings, connector=BoomConnector(), sleep=lambda delay: asyncio.sleep(0))

    async def frames() -> AsyncIterator[Frame]:
        yield Frame(sequence=0, timestamp=0.0, payload=b"x")

    await client.stream(frames())
    assert attempts == 2

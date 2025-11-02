import asyncio
from contextlib import asynccontextmanager

import pytest

from pi_capture.config import Frame, Settings
from pi_capture.service import run


@pytest.mark.asyncio
async def test_run_without_device(monkeypatch):
    class DummyChunker:
        def __init__(self, settings):
            self.settings = settings
            self.stopped = False

        def stop(self):
            self.stopped = True

        async def frames(self):
            yield Frame(sequence=0, timestamp=0.0, payload=b"ok")

    class DummyClient:
        def __init__(self, settings):
            self.settings = settings
            self.sent = False

        async def stream(self, frames):
            self.sent = True
            await frames.__anext__()

    monkeypatch.setattr("pi_capture.service.AudioChunker", DummyChunker)
    monkeypatch.setattr("pi_capture.service.AudioWebSocketClient", DummyClient)
    await run(Settings(device_name=""))


@pytest.mark.asyncio
async def test_run_with_device(monkeypatch):
    calls = []

    class DummyManager:
        def __init__(self, name):
            calls.append(("manager", name))

        def ensure_paired(self):
            calls.append(("paired",))

        def connect(self):
            calls.append(("connect",))

        def connection_state(self):
            calls.append(("state",))
            return "Connected: yes"

    class DummyChunker:
        def __init__(self, settings):
            pass

        def stop(self):
            pass

        async def frames(self):
            yield Frame(sequence=0, timestamp=0.0, payload=b"ok")

    class DummyClient:
        def __init__(self, settings):
            pass

        async def stream(self, frames):
            await frames.__anext__()

    monkeypatch.setattr("pi_capture.service.BluetoothManager", DummyManager)
    monkeypatch.setattr("pi_capture.service.ensure_bluetooth_ready", lambda manager: calls.append(("ready",)))
    monkeypatch.setattr("pi_capture.service.AudioChunker", DummyChunker)
    monkeypatch.setattr("pi_capture.service.AudioWebSocketClient", DummyClient)
    await run(Settings(device_name="BoomMic"))
    assert ("manager", "BoomMic") in calls
    assert ("ready",) in calls

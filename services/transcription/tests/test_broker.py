import asyncio

import pytest

from transcription.broker import TranscriptBroker
from transcription.config import TranscriptEvent


@pytest.mark.asyncio
async def test_broker_publish_and_subscribe():
    broker = TranscriptBroker()
    event = TranscriptEvent(text="hello", confidence=0.9, start=0.0, end=1.0)

    async with broker.subscribe() as queue:
        broker.publish(event)
        received = await asyncio.wait_for(queue.get(), timeout=0.1)
        assert received.text == "hello"
        assert broker.last_event() == event


def test_broker_drops_without_subscribers(caplog):
    broker = TranscriptBroker()
    event = TranscriptEvent(text="noop", confidence=0.5, start=0.0, end=0.1)
    broker.publish(event)
    assert "Dropping event" in caplog.text
    assert broker.last_event() == event

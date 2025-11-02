import json

import numpy as np
from fastapi.testclient import TestClient

from transcription.app import app, broker
from transcription.config import TranscriptEvent


def test_websocket_audio_endpoint_generates_event():
    client = TestClient(app)
    with client.websocket_connect("/audio") as websocket:
        websocket.send_text(json.dumps({"sample_rate": 16000}))
        payload = (np.ones(3200, dtype="<i2")).tobytes()
        websocket.send_bytes(payload)
    event = broker.last_event()
    assert event is not None
    assert event.text.startswith("RMS=")


def test_sse_events_stream():
    client = TestClient(app)
    event = TranscriptEvent(text="hello world", confidence=0.9, start=0.0, end=1.0)
    with client.stream("GET", "/events") as response:
        broker.publish(event)
        lines = []
        for line in response.iter_lines():
            if line:
                lines.append(line)
                break
    assert any("hello world" in line for line in lines)

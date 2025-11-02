# Pi Capture Service

Bluetooth microphone capture daemon intended for Raspberry Pi 5 devices. The service
pairs with a configured microphone, normalises the audio stream, and forwards Opus
encoded packets to the transcription backend via WebSocket.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
python -m pi_capture.service
```

## Features

- Automatic bluetoothctl pairing and reconnection loop.
- Low-latency chunking using `sounddevice` callbacks and `numpy` buffers.
- WebSocket client with heartbeat/metrics hooks.
- 100% test coverage enforced via `pytest --cov`.

## Configuration

Environment variables:

| Name | Default | Description |
| --- | --- | --- |
| `PI_CAPTURE_DEVICE_NAME` | | Bluetooth microphone name to bind. |
| `PI_CAPTURE_SAMPLE_RATE` | 16000 | Sample rate in Hz. |
| `PI_CAPTURE_FRAME_MS` | 40 | Frame duration in milliseconds. |
| `PI_CAPTURE_ENDPOINT` | ws://localhost:8765/audio | WebSocket URL for the transcription service. |
| `PI_CAPTURE_RECONNECT_DELAY` | 3.0 | Seconds to wait before reconnection attempts. |

## Systemd Service

An example service file is included in `ops/systemd/pi-capture.service`.

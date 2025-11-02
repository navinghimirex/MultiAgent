# MultiAgent Realtime Transcription Suite

```text
Bluetooth Mic
    | (A2DP/HFP)
    v
Raspberry Pi 5 Capture Node
    - bluetoothctl pairing
    - ALSA loopback + sounddevice chunker
    | 40ms PCM frames (16 kHz mono)
    v
WebSocket (Opus/PCM) over TLS
    v
Transcription Service (FastAPI)
    - WS ingest -> buffer window
    - faster-whisper or simulated engine
    - pub/sub broker (in-memory / Redis-ready)
    v
Server-Sent Events (SSE)
    v
Next.js Realtime UI
    - App Router API proxy
    - Tailwind cinematic canvas
    - Live status + historical captions
```

## Components

| Path | Description | Key Tech |
| --- | --- | --- |
| `devices/pi-capture` | Raspberry Pi capture daemon handling Bluetooth prep, PCM chunking, and WebSocket streaming. | Python 3.11, sounddevice, websockets, pydantic |
| `services/transcription` | Low-latency transcription backend serving WebSocket audio ingest and SSE transcript fan-out. | FastAPI, faster-whisper, asyncio |
| `apps/transcription-ui` | Full-screen Next.js App Router UI for realtime caption display. | Next.js 16, React 19, Tailwind CSS 4 |
| `ops/systemd/pi-capture.service` | Systemd unit example for deploying the capture daemon on Raspberry Pi. | systemd |

## Local Development

1. **Pi Capture**
   ```bash
   cd devices/pi-capture
   python -m venv .venv && source .venv/bin/activate
   pip install -e .[dev]
   pytest
   python -m pi_capture.service
   ```

2. **Transcription Service**
   ```bash
   cd services/transcription
   python -m venv .venv && source .venv/bin/activate
   pip install -e .[dev]
   pytest
   uvicorn transcription.app:app --reload
   ```

3. **Realtime UI**
   ```bash
   cd apps/transcription-ui
   npm install
   npm run lint
   npm run test
   npm run dev
   ```

Set `TRANSCRIPTION_EVENTS_URL` in the UI (default `http://localhost:8000/events`) and point the capture daemon to the service via `PI_CAPTURE_ENDPOINT`.

## Deployment Notes

- Use Docker Compose or Kubernetes to co-locate transcription service and UI with shared Redis/NATS if scaling beyond a single node.
- Pair the Bluetooth microphone during provisioning and enable the provided systemd unit for resilience.
- Monitor latency, confidence scores, and packet loss via Prometheus/Grafana exporters; hooks in the transcription service are ready for extension.

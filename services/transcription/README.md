# Transcription Service

FastAPI-based microservice that ingests audio frames over WebSocket and
pushes realtime transcripts to HTTP clients via Server-Sent Events (SSE).

## Running locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
uvicorn transcription.app:app --reload
```

## Endpoints

- `WS /audio` – Expect a JSON handshake with `sample_rate`, then binary PCM
  frames (`int16`, little-endian). Forwards transcripts to subscribers.
- `GET /events` – SSE stream of transcript events for consumers like the Next.js UI.

## Configuration

Environment variables prefixed with `TRANSCRIPTION_`:

| Name | Default | Description |
| --- | --- | --- |
| `TRANSCRIPTION_HOST` | `0.0.0.0` | Bind address |
| `TRANSCRIPTION_PORT` | `8000` | HTTP port |
| `TRANSCRIPTION_MODEL_NAME` | `base.en` | Whisper model |
| `TRANSCRIPTION_COMPUTE_TYPE` | `int8` | Compute precision |
| `TRANSCRIPTION_WINDOW_MS` | `2000` | Audio window for inference |
| `TRANSCRIPTION_SIMULATE_IF_UNAVAILABLE` | `true` | Use simulated engine when Whisper missing |

## Testing

`pytest` enforces 100% coverage; sample PCM fixtures demonstrate the audio pipeline.

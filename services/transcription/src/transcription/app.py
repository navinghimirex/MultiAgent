from __future__ import annotations

import asyncio
import json
from typing import AsyncIterator

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from loguru import logger

from .broker import TranscriptBroker
from .config import Settings, TranscriptEvent
from .engine import build_engine

app = FastAPI(title="Transcription Service")
settings = Settings()
broker = TranscriptBroker()
engine = build_engine(settings)


async def get_broker() -> TranscriptBroker:
    return broker


async def get_engine():
    return engine


async def sse_iterator(broker: TranscriptBroker) -> AsyncIterator[str]:
    async with broker.subscribe() as queue:
        while True:
            event = await queue.get()
            yield f"data: {event.sse_payload()}\n\n"


@app.websocket("/audio")
async def websocket_audio(
    websocket: WebSocket,
    broker: TranscriptBroker = Depends(get_broker),
    engine=Depends(get_engine),
) -> None:
    await websocket.accept()
    metadata = await websocket.receive_text()
    info = json.loads(metadata)
    sample_rate = int(info.get("sample_rate", 16000))
    session = engine.create_session(sample_rate)
    logger.info("Audio session started at %s Hz", sample_rate)
    try:
        while True:
            chunk = await websocket.receive_bytes()
            events = await session.feed(chunk)
            for event in events:
                broker.publish(event)
    except WebSocketDisconnect:
        logger.info("Audio session closed.")


@app.get("/events")
async def events(broker: TranscriptBroker = Depends(get_broker)):
    return StreamingResponse(sse_iterator(broker), media_type="text/event-stream")

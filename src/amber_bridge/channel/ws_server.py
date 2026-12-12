"""WebSocket server speaking the device protocol (docs/protocol.md), one
DeviceSession per connected device."""

from __future__ import annotations

import asyncio
import itertools
import json
import logging

from websockets.asyncio.server import ServerConnection, serve
from websockets.exceptions import ConnectionClosed

from amber_bridge.contracts import SAMPLE_RATE, Assistant
from amber_bridge.conversation import TurnRunner

PROTOCOL_VERSION = 1
CHUNK = 4096  # bytes per binary frame = 128 ms of audio
PACE_S = 0.1  # send speech at about real time so a small ESP32 buffer keeps up
log = logging.getLogger("amber.channel")
_ids = itertools.count(1)


class DeviceSession:
    """Protocol state for one device; also its DeviceOutput."""

    def __init__(self, ws: ServerConnection, runner: TurnRunner, assistant: Assistant | None):
        self.ws, self.runner, self.assistant = ws, runner, assistant
        self.id = next(_ids)
        self.device_id = "?"
        self.caps: list[str] = []
        self.conversation = None
        self.recording = False
        self.audio = bytearray()
        self.turn: asyncio.Task | None = None

    # ---- DeviceOutput ----------------------------------------------------
    async def _send(self, **msg) -> None:
        try:
            await self.ws.send(json.dumps(msg, ensure_ascii=False))
        except ConnectionClosed:
            pass

    async def state(self, value: str) -> None:
        await self._send(type="state", value=value)

    async def transcript(self, text: str) -> None:
        await self._send(type="transcript", text=text)

    async def reply(self, text: str) -> None:
        await self._send(type="reply", text=text)

    async def haptic(self, pattern: str) -> None:
        await self._send(type="haptic", pattern=pattern)

    async def error(self, message: str) -> None:
        await self._send(type="error", message=message)

    async def speak(self, pcm: bytes) -> None:
        if not pcm:
            return
        await self.state("speaking")
        await self._send(type="audio_start", rate=SAMPLE_RATE, bits=16, channels=1)
        try:
            for i in range(0, len(pcm), CHUNK):
                await self.ws.send(pcm[i : i + CHUNK])
                await asyncio.sleep(PACE_S)
        finally:
            await self._send(type="audio_end")

    # ---- incoming --------------------------------------------------------
    async def run(self) -> None:
        async for frame in self.ws:
            if isinstance(frame, bytes):
                if self.recording:
                    self.audio.extend(frame)
                continue
            try:
                msg = json.loads(frame)
            except json.JSONDecodeError:
                await self.error("bad JSON")
                continue
            await self.handle(msg)

    async def handle(self, msg: dict) -> None:
        kind, action = msg.get("type"), msg.get("action")
        if kind == "hello":
            self.device_id = str(msg.get("device_id", "?"))
            self.caps = [str(c) for c in msg.get("caps", [])]
            if self.assistant is not None:
                self.conversation = self.assistant.new_conversation(self.caps)
            log.info("device %s connected (caps: %s)", self.device_id, ", ".join(self.caps))
            await self._send(type="hello_ack", session=self.id, protocol=PROTOCOL_VERSION)
            await self.state("idle")
        elif kind == "button" and action == "down":
            self.cancel_turn()  # pressing again interrupts amber (barge-in)
            self.recording = True
            self.audio.clear()
            await self.state("listening")
        elif kind == "button" and action == "up" and self.recording:
            self.recording = False
            self._start(audio=bytes(self.audio))
            self.audio.clear()  # raw audio is not kept after the turn starts
        elif kind == "text":
            self.cancel_turn()
            self._start(text=str(msg.get("text", "")))
        elif kind == "ping":
            await self._send(type="pong")

    def _start(self, audio: bytes | None = None, text: str | None = None) -> None:
        self.turn = asyncio.create_task(
            self.runner.run(self, self.conversation, self.caps, audio=audio, text=text)
        )

    def cancel_turn(self) -> None:
        if self.turn and not self.turn.done():
            self.turn.cancel()


def serve_devices(host: str, port: int, runner: TurnRunner, assistant: Assistant | None):
    """Return the websockets server; use it as `async with serve_devices(...)`."""

    async def handler(ws: ServerConnection) -> None:
        session = DeviceSession(ws, runner, assistant)
        try:
            await session.run()
        except ConnectionClosed:
            pass
        finally:
            session.cancel_turn()
            log.info("device %s disconnected", session.device_id)

    return serve(handler, host, port, max_size=2**22)

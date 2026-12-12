"""Contracts between the bridge's modules. Adapters implement these; the
conversation module depends only on them. Audio is always PCM s16le mono 16 kHz
(docs/protocol.md)."""

from __future__ import annotations

from typing import Any, Protocol

SAMPLE_RATE = 16000


class SpeechToText(Protocol):
    async def transcribe(self, pcm: bytes) -> str: ...


class TextToSpeech(Protocol):
    @property
    def enabled(self) -> bool: ...

    async def synthesize(self, text: str) -> bytes: ...


class Conversation(Protocol):
    """One ongoing conversation with one device."""

    async def respond(self, user_text: str) -> str: ...


class Assistant(Protocol):
    def new_conversation(self, device_caps: list[str]) -> Conversation: ...


class ToolProvider(Protocol):
    """Tools offered to the assistant (amber memory and other MCP servers)."""

    @property
    def tool_defs(self) -> list[dict[str, Any]]: ...

    async def call(self, name: str, args: dict[str, Any]) -> tuple[str, bool]:
        """Run a tool. Returns (result text, is_error); never raises."""
        ...


class DeviceOutput(Protocol):
    """What a turn can make the device do. The channel implements this."""

    async def state(self, value: str) -> None: ...

    async def transcript(self, text: str) -> None: ...

    async def reply(self, text: str) -> None: ...

    async def haptic(self, pattern: str) -> None: ...

    async def speak(self, pcm: bytes) -> None: ...

    async def error(self, message: str) -> None: ...

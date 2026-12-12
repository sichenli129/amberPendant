"""Fakes for the bridge contracts and the Anthropic client. No network, no money."""

from __future__ import annotations

import types

B = types.SimpleNamespace


class FakeSTT:
    async def transcribe(self, pcm: bytes) -> str:
        return f"who is my friend ({len(pcm)} bytes)" if pcm else ""


class FakeTTS:
    enabled = True

    async def synthesize(self, text: str) -> bytes:
        return b"\x00\x00" * 16000  # 1 s of silence


class FakeMessages:
    """First call asks for the amber recall tool, second call answers."""

    def __init__(self):
        self.calls: list[dict] = []

    async def create(self, **kw):
        self.calls.append(kw)
        last = kw["messages"][-1]
        if last["role"] == "user" and isinstance(last["content"], str):
            return B(
                stop_reason="tool_use",
                content=[B(type="tool_use", id="tu1", name="amber__recall", input={"query": "friend"})],
            )
        return B(stop_reason="end_turn", content=[B(type="text", text="Your friend studies Industrial Design.")])


class FakeAnthropic:
    def __init__(self):
        self.beta = B(messages=FakeMessages())

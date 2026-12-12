"""End-to-end turn with the real channel, conversation, Claude adapter, MCP
adapter and simulator, and fakes for speech and the Anthropic API."""

from __future__ import annotations

import asyncio
import json
import sys
import wave
from pathlib import Path

import numpy as np

from amber_bridge.channel import serve_devices
from amber_bridge.claude import ClaudeAssistant
from amber_bridge.conversation import TurnRunner
from amber_bridge.mcp_tools import MCPTools
from fakes import FakeAnthropic, FakeSTT, FakeTTS

HERE = Path(__file__).parent
PORT = 8799


def write_tone(path: Path) -> None:
    t = np.arange(16000) / 16000
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(16000)
        w.writeframes((np.sin(2 * np.pi * 440 * t) * 8000).astype(np.int16).tobytes())


def test_voice_turn_reaches_claude_and_amber(tmp_path: Path) -> None:
    cfg = tmp_path / "mcp_servers.json"
    cfg.write_text(json.dumps({"mcpServers": {"amber": {
        "command": sys.executable, "args": [str(HERE / "fake_amber_server.py")]}}}))
    wav = tmp_path / "tone.wav"
    write_tone(wav)
    client = FakeAnthropic()

    async def scenario() -> str:
        async with MCPTools(cfg) as tools:
            assert [t["name"] for t in tools.tool_defs] == ["amber__recall", "amber__remember"]
            assistant = ClaudeAssistant("persona", tools, "claude-opus-5-5", "low", client=client)
            runner = TurnRunner(FakeSTT(), FakeTTS(), "assistant")
            async with serve_devices("127.0.0.1", PORT, runner, assistant):
                proc = await asyncio.create_subprocess_exec(
                    sys.executable, "-m", "device_sim", "--url", f"ws://127.0.0.1:{PORT}",
                    "--wav", str(wav), "--no-audio-out", stdout=asyncio.subprocess.PIPE)
                out, _ = await asyncio.wait_for(proc.communicate(), 60)
                assert proc.returncode == 0
                return out.decode("utf-8", "replace")

    out = asyncio.run(scenario())
    assert "you   › who is my friend (32000 bytes)" in out
    assert "amber › Your friend studies Industrial Design." in out
    assert "speaking" in out and out.rstrip().endswith("idle]")
    first, second = client.beta.messages.calls
    assert first["model"] == "claude-opus-5-5" and first["fallbacks"] == "default"
    tool_result = second["messages"][2]["content"][0]
    assert tool_result["content"] == "Sichen's friend studies Industrial Design."
    assert tool_result["is_error"] is False


def test_captions_mode_skips_claude() -> None:
    sent: list[tuple[str, str]] = []

    class Out:
        async def state(self, v): sent.append(("state", v))
        async def transcript(self, t): sent.append(("transcript", t))
        async def reply(self, t): sent.append(("reply", t))
        async def haptic(self, p): sent.append(("haptic", p))
        async def speak(self, pcm): sent.append(("speak", str(len(pcm))))
        async def error(self, m): sent.append(("error", m))

    runner = TurnRunner(FakeSTT(), FakeTTS(), "captions")
    asyncio.run(runner.run(Out(), None, ["mic", "speaker"], audio=b"\x01\x00" * 8000))
    assert [k for k, _ in sent] == ["state", "transcript", "state"]
    assert sent[-1] == ("state", "idle")


def test_empty_audio_buzzes_and_returns_to_idle() -> None:
    sent: list[str] = []

    class Out:
        async def state(self, v): sent.append(v)
        async def haptic(self, p): sent.append("haptic:" + p)

    asyncio.run(TurnRunner(FakeSTT(), FakeTTS(), "assistant").run(Out(), None, [], audio=b""))
    assert sent == ["thinking", "haptic:double", "idle"]

"""Composition root: the only place that builds concrete implementations.

    amber-bridge                       # or: python -m amber_bridge
    AMBER_MODE=captions amber-bridge   # speech-to-text only, no Claude
"""

from __future__ import annotations

import asyncio
import logging
import socket

from amber_bridge import settings as settings_mod
from amber_bridge.channel import serve_devices
from amber_bridge.claude import ClaudeAssistant
from amber_bridge.conversation import TurnRunner
from amber_bridge.mcp_tools import MCPTools
from amber_bridge.speech import OsTextToSpeech, WhisperSpeechToText

log = logging.getLogger("amber")


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no packet is sent; picks the LAN interface
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


async def main(cfg: settings_mod.Settings) -> None:
    async with MCPTools(cfg.mcp_config_path) as tools:
        stt = WhisperSpeechToText(cfg.stt_model, cfg.stt_language, cfg.stt_device)
        tts = OsTextToSpeech(cfg.tts_engine, cfg.tts_voice)
        assistant = None
        if cfg.mode == "assistant":
            persona = cfg.persona_path.read_text(encoding="utf-8").strip()
            assistant = ClaudeAssistant(persona, tools, cfg.model, cfg.effort, cfg.anthropic_api_key)
        runner = TurnRunner(stt, tts, cfg.mode)
        log.info("mode=%s model=%s tts=%s stt=whisper-%s", cfg.mode, cfg.model, tts.engine, cfg.stt_model)
        async with serve_devices(cfg.host, cfg.port, runner, assistant):
            log.info("bridge ready: ws://%s:%d  (simulator: ws://localhost:%d)", lan_ip(), cfg.port, cfg.port)
            await asyncio.Future()


def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s", datefmt="%H:%M:%S")
    try:
        asyncio.run(main(settings_mod.load()))
    except KeyboardInterrupt:
        pass

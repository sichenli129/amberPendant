"""One push-to-talk turn, independent of how the device is connected."""

from __future__ import annotations

import logging

from amber_bridge.contracts import (
    SAMPLE_RATE,
    Conversation,
    DeviceOutput,
    SpeechToText,
    TextToSpeech,
)

log = logging.getLogger("amber.turn")


class TurnRunner:
    def __init__(self, stt: SpeechToText, tts: TextToSpeech, mode: str):
        self.stt = stt
        self.tts = tts
        self.mode = mode  # "assistant" or "captions"

    async def run(
        self,
        out: DeviceOutput,
        conversation: Conversation | None,
        caps: list[str],
        audio: bytes | None = None,
        text: str | None = None,
    ) -> None:
        """Run a turn. Expected failures are reported to the device, not raised."""
        try:
            await out.state("thinking")
            if audio is not None:
                log.info("heard %.1f s of audio", len(audio) / (SAMPLE_RATE * 2))
                text = await self.stt.transcribe(audio)
            text = (text or "").strip()
            if not text:
                await out.haptic("double")  # "didn't catch that"
                return
            log.info("you: %s", text)
            await out.transcript(text)

            if self.mode == "captions" or conversation is None:
                return

            answer = await conversation.respond(text)
            log.info("amber: %s", answer)
            await out.reply(answer)

            if "speaker" in caps and self.tts.enabled and answer:
                await out.speak(await self.tts.synthesize(answer))
            elif "haptic" in caps:
                await out.haptic("short")
        except Exception as e:  # error boundary: the device must always get back to idle
            log.exception("turn failed")
            await out.error(f"{type(e).__name__}: {e}")
        finally:
            await out.state("idle")

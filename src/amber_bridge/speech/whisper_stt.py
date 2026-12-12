"""SpeechToText on faster-whisper, running locally (free, offline after the
first model download)."""

from __future__ import annotations

import asyncio

import numpy as np

from amber_bridge.contracts import SAMPLE_RATE

MIN_SECONDS = 0.3  # shorter clips are button bounces, not speech


class WhisperSpeechToText:
    def __init__(self, model_size: str = "base", language: str | None = None):
        self.model_size = model_size
        self.language = language  # None = auto-detect
        self._model = None  # loaded on first use, so importing stays cheap

    def _load(self):
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(self.model_size, device="auto", compute_type="int8")
        return self._model

    def _transcribe_sync(self, pcm: bytes) -> str:
        if len(pcm) < SAMPLE_RATE * 2 * MIN_SECONDS:
            return ""
        audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
        segments, _info = self._load().transcribe(
            audio, language=self.language, vad_filter=True, beam_size=1
        )
        return " ".join(s.text.strip() for s in segments).strip()

    async def transcribe(self, pcm: bytes) -> str:
        return await asyncio.to_thread(self._transcribe_sync, pcm)

"""TextToSpeech with the operating system's own voice: Windows SAPI (pyttsx3),
macOS `say`, Linux `espeak-ng`. Output is resampled to 16 kHz mono."""

from __future__ import annotations

import asyncio
import platform
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from amber_bridge.contracts import SAMPLE_RATE


def default_engine() -> str:
    system = platform.system()
    if system == "Windows":
        return "pyttsx3"
    if system == "Darwin":
        return "say"
    if shutil.which("espeak-ng") or shutil.which("espeak"):
        return "espeak"
    return "none"


def wav_to_pcm16k(path: Path) -> bytes:
    with wave.open(str(path), "rb") as w:
        ch, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise RuntimeError(f"TTS produced {width * 8}-bit audio; expected 16-bit")
    a = np.frombuffer(raw, dtype=np.int16)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1).astype(np.int16)
    if rate != SAMPLE_RATE and len(a):
        n_out = int(len(a) * SAMPLE_RATE / rate)
        a = np.interp(np.linspace(0, len(a) - 1, n_out), np.arange(len(a)), a).astype(np.int16)
    return a.tobytes()


class OsTextToSpeech:
    def __init__(self, engine: str | None = None, voice: str | None = None):
        self.engine = (engine or default_engine()).lower()
        self.voice = voice

    @property
    def enabled(self) -> bool:
        return self.engine != "none"

    def _synth_sync(self, text: str) -> bytes:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "tts.wav"
            if self.engine == "say":
                cmd = ["say", "-o", str(out), "--file-format=WAVE", f"--data-format=LEI16@{SAMPLE_RATE}"]
                subprocess.run(cmd + (["-v", self.voice] if self.voice else []) + [text], check=True)
            elif self.engine == "espeak":
                exe = shutil.which("espeak-ng") or shutil.which("espeak")
                cmd = [exe, "-w", str(out)] + (["-v", self.voice] if self.voice else [])
                subprocess.run(cmd + [text], check=True)
            elif self.engine == "pyttsx3":
                import pyttsx3

                eng = pyttsx3.init()
                if self.voice:
                    eng.setProperty("voice", self.voice)
                eng.save_to_file(text, str(out))
                eng.runAndWait()
            else:
                return b""
            return wav_to_pcm16k(out)

    async def synthesize(self, text: str) -> bytes:
        if not self.enabled or not text.strip():
            return b""
        return await asyncio.to_thread(self._synth_sync, text)

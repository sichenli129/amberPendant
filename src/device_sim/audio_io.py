"""Laptop audio standing in for the ESP32's I2S mic and amp: 16 kHz mono PCM."""

from __future__ import annotations

import asyncio
import threading

RATE = 16000
CHUNK_SAMPLES = 2048  # 128 ms -> 4096 bytes per frame


class Speaker:
    """Plays PCM as it arrives (like the I2S amp would)."""

    def __init__(self):
        import sounddevice as sd

        self._buf = bytearray()
        self._lock = threading.Lock()
        self._stream = sd.RawOutputStream(samplerate=RATE, channels=1, dtype="int16", callback=self._cb)
        self._stream.start()

    def _cb(self, outdata, frames, _time, _status):
        n = len(outdata)
        with self._lock:
            chunk = bytes(self._buf[:n])
            del self._buf[:n]
        outdata[: len(chunk)] = chunk
        outdata[len(chunk) :] = b"\x00" * (n - len(chunk))

    def play(self, pcm: bytes) -> None:
        with self._lock:
            self._buf.extend(pcm)

    def stop(self) -> None:
        with self._lock:
            self._buf.clear()


class Mic:
    """Captures 16 kHz mono PCM and hands chunks to the asyncio loop."""

    def __init__(self, loop: asyncio.AbstractEventLoop, queue: asyncio.Queue):
        import sounddevice as sd

        self._loop, self._queue = loop, queue
        self._stream = sd.RawInputStream(
            samplerate=RATE, channels=1, dtype="int16", blocksize=CHUNK_SAMPLES, callback=self._cb
        )
        self.active = False
        self._stream.start()

    def _cb(self, indata, _frames, _time, _status):
        if self.active:
            self._loop.call_soon_threadsafe(self._queue.put_nowait, bytes(indata))

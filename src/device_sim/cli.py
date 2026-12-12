"""Simulated amberPendant device. Pretends to be the ESP32: laptop mic = I2S mic,
laptop speaker = I2S amp, Enter key = the push-to-talk button, terminal = LED/haptic.

    amber-device-sim                      # talk: Enter to start, Enter to stop
    amber-device-sim --text               # type instead of talking
    amber-device-sim --wav hello.wav      # send a recording once (for tests)
    amber-device-sim --caps mic,haptic    # pretend the device has no speaker

It speaks exactly the protocol in docs/protocol.md, so a real board can replace it.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import wave

import numpy as np
from websockets.asyncio.client import ClientConnection, connect

from device_sim.audio_io import CHUNK_SAMPLES, RATE, Mic, Speaker

STATE_ICON = {"idle": "⚪ idle", "listening": "🔴 listening", "thinking": "🟡 thinking", "speaking": "🟢 speaking"}
HAPTIC = {"short": "·", "double": "··", "long": "—"}


async def receiver(ws: ClientConnection, speaker: Speaker | None, done: asyncio.Event | None) -> None:
    async for frame in ws:
        if isinstance(frame, bytes):
            if speaker:
                speaker.play(frame)
            continue
        msg = json.loads(frame)
        t = msg.get("type")
        if t == "state":
            print(f"   [{STATE_ICON.get(msg['value'], msg['value'])}]")
            if msg["value"] == "idle" and done is not None and getattr(receiver, "turned", False):
                done.set()
        elif t == "transcript":
            receiver.turned = True
            print(f"   you   › {msg['text']}")
        elif t == "reply":
            print(f"   amber › {msg['text']}")
        elif t == "haptic":
            print(f"   [buzz {HAPTIC.get(msg.get('pattern'), msg.get('pattern'))}]")
        elif t == "error":
            receiver.turned = True
            print(f"   [error] {msg.get('message')}")
        elif t == "hello_ack":
            print(f"   connected (session {msg.get('session')})")


async def run_voice(ws: ClientConnection, speaker: Speaker | None) -> None:
    loop = asyncio.get_running_loop()
    q: asyncio.Queue[bytes] = asyncio.Queue()
    mic = Mic(loop, q)

    async def pump():
        while True:
            await ws.send(await q.get())

    pump_task = asyncio.create_task(pump())
    print("Press Enter to start talking, Enter again to stop. Ctrl+C to quit.")
    try:
        while True:
            await asyncio.to_thread(sys.stdin.readline)
            if speaker:
                speaker.stop()
            await ws.send(json.dumps({"type": "button", "action": "down"}))
            mic.active = True
            await asyncio.to_thread(sys.stdin.readline)
            mic.active = False
            await asyncio.sleep(0.05)
            while not q.empty():
                await ws.send(q.get_nowait())
            await ws.send(json.dumps({"type": "button", "action": "up"}))
    finally:
        pump_task.cancel()


async def run_text(ws: ClientConnection) -> None:
    print("Type a message and press Enter. Ctrl+C to quit.")
    while True:
        line = (await asyncio.to_thread(sys.stdin.readline))
        if not line:
            return
        if line.strip():
            await ws.send(json.dumps({"type": "text", "text": line.strip()}))


def load_wav_16k(path: str) -> bytes:
    with wave.open(path, "rb") as w:
        ch, width, rate = w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(w.getnframes())
    if width != 2:
        sys.exit("WAV must be 16-bit")
    a = np.frombuffer(raw, dtype=np.int16)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1).astype(np.int16)
    if rate != RATE:
        n = int(len(a) * RATE / rate)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.int16)
    return a.tobytes()


async def run_wav(ws: ClientConnection, path: str, done: asyncio.Event) -> None:
    pcm = load_wav_16k(path)
    await ws.send(json.dumps({"type": "button", "action": "down"}))
    for i in range(0, len(pcm), CHUNK_SAMPLES * 2):
        await ws.send(pcm[i : i + CHUNK_SAMPLES * 2])
        await asyncio.sleep(0.02)
    await ws.send(json.dumps({"type": "button", "action": "up"}))
    await asyncio.wait_for(done.wait(), timeout=180)


async def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="ws://localhost:8765")
    p.add_argument("--device-id", default="sim-001")
    p.add_argument("--caps", default="mic,speaker,button,haptic,led")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--text", action="store_true", help="type instead of using the mic")
    mode.add_argument("--wav", help="send this WAV file once, print the answer, exit")
    p.add_argument("--no-audio-out", action="store_true", help="don't play replies")
    args = p.parse_args()

    caps = [c.strip() for c in args.caps.split(",") if c.strip()]
    speaker = None
    if "speaker" in caps and not args.no_audio_out:
        try:
            speaker = Speaker()
        except Exception as e:
            print(f"(no audio output: {e})")

    async with connect(args.url, max_size=2**22) as ws:
        await ws.send(json.dumps({
            "type": "hello", "device_id": args.device_id, "fw": "sim-0.1", "caps": caps,
            "audio": {"rate": RATE, "bits": 16, "channels": 1},
        }))
        done = asyncio.Event() if args.wav else None
        recv = asyncio.create_task(receiver(ws, speaker, done))
        try:
            if args.wav:
                await run_wav(ws, args.wav, done)
                await asyncio.sleep(0.5)
            elif args.text:
                await run_text(ws)
            else:
                await run_voice(ws, speaker)
        finally:
            recv.cancel()


def run() -> None:
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nbye")

# 0001. Device link: WebSocket over Wi-Fi with raw 16 kHz PCM

Status: Accepted
Date: 2026-12-12

## Context

amberPendant's ESP32 is meant to be a thin I/O core that can be put into
different accessories. All intelligence (speech-to-text, Claude, amber memory,
text-to-speech) runs on a bridge on the laptop. The link between them must be
easy on an ESP32-S3, debuggable from a laptop, and identical for the simulator
and the real board so the simulator is a true stand-in.

## Decision

The device connects to the bridge with a WebSocket over Wi-Fi. Control and
captions are JSON text frames; audio is raw PCM s16le, mono, 16 kHz in binary
frames of at most 4096 bytes. Push-to-talk delimits a turn. The contract is
`../protocol.md`, version 1.

## Alternatives considered

- Bluetooth LE to the laptop or phone: too little bandwidth for comfortable
  16 kHz audio both ways, and pairing makes the simulator less faithful.
- Compressed audio (Opus): saves bandwidth, but adds an encoder to the
  firmware and a decoder to the bridge; not needed on a local network.
- The ESP32 calling the Claude API directly: puts API keys and TLS on the
  device and leaves no place for local speech-to-text or amber memory.
- MQTT: needs a broker and is awkward for streaming audio.
- A chip emulator (Wokwi) instead of a laptop simulator: no real mic/speaker,
  and it tests the firmware rather than the experience.

## Consequences

The firmware needs only I2S in/out, a button, and a WebSocket client. The
pendant needs Wi-Fi and a bridge nearby; using it away from the laptop later
means moving the bridge to a phone or server, not changing the device. Plain
`ws://` without device authentication is acceptable on a home network only;
revisit (TLS, a pairing token) before any demo on shared Wi-Fi.

# amberPendant — Current Version

The only home for implementation status. Module READMEs link here instead of
restating it. Claim a capability only at its honest verification level.

Version: 0.1.0

## Implemented and tested

- Device protocol v1 (`docs/protocol.md`) on both sides: bridge channel and
  simulator. Tested end to end with fakes for speech and the Claude API.
- Turn flow: audio → transcript → answer → speech, with captions-only mode and
  "didn't catch that" haptic on empty audio. Tested with fakes.
- Claude adapter tool loop with MCP tools: a real stdio MCP server (a fake
  amber) is started, listed, and called. The Claude API itself is faked.
- MCP over streamable HTTP with a bearer token from the environment, the way
  the real amber server is reached; a wrong token or unset variable gives no
  tools instead of an error. Tested against a fake amber HTTP server.
- Settings parsing and validation.

## Implemented, not field-tested

- Real Claude API calls (Claude Opus 5.5, adaptive thinking, effort `low`,
  server-side refusal fallback, prompt caching).
- Local Whisper speech-to-text (faster-whisper).
- OS text-to-speech: Windows SAPI via pyttsx3, macOS `say`, Linux espeak.
- Simulator mic capture and speaker playback (sounddevice).
- Connecting to the real amber memory MCP server.

## Designed or stubbed, not implemented

- ESP32 firmware (target board: XIAO ESP32S3 Sense, not chosen finally).
- Hardware and enclosure.

## Automated test coverage

- `tests/test_round_trip.py`: full voice turn through the real channel,
  simulator, Claude adapter and MCP adapter; captions mode; empty audio.
- `tests/test_mcp_tools.py`: MCP over HTTP with a bearer token from the
  environment, wrong token, unset variable.
- `tests/test_settings.py`: defaults, overrides, secret.json, validation.

## Current limitations

- Never run on Sichen's laptop (Windows) yet; nothing has used a real mic,
  speaker, Whisper model, Claude API key, or the real amber server.
- Push-to-talk only; no streaming captions while speaking.
- The bridge serves plain `ws://` on the LAN with no device authentication.
- Conversation history lives in memory per connection and is lost on
  reconnect.

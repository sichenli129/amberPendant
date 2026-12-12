# tests

Automated tests for the bridge and the simulator. They use fakes only: no
Claude API calls, no money, no microphone or speaker. How to run them and what
each change needs: `../docs/testing.md`.

| File | Responsible for |
| --- | --- |
| `test_round_trip.py` | A full turn through the real channel, simulator, Claude adapter and MCP adapter; captions mode; empty audio |
| `test_mcp_tools.py` | MCP over streamable HTTP with a bearer token from the environment; wrong token; unset variable |
| `test_whisper_fallback.py` | Whisper reloads on the CPU when CUDA libraries are missing |
| `test_settings.py` | Configuration defaults, overrides, `secret.json`, validation |
| `fakes.py` | Fake speech-to-text, text-to-speech and Anthropic client |
| `fake_amber_server.py` | A tiny MCP server standing in for amber memory (stdio, or HTTP with a token check) |
| `conftest.py` | Puts this folder on the import path for the fakes |

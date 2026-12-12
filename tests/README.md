# tests

Automated tests for the bridge and the simulator. They use fakes only: no
Claude API calls, no money, no microphone or speaker. How to run them and what
each change needs: `../docs/testing.md`.

| File | Responsible for |
| --- | --- |
| `test_round_trip.py` | A full turn through the real channel, simulator, Claude adapter and MCP adapter; captions mode; empty audio |
| `test_settings.py` | Configuration defaults, overrides, `secret.json`, validation |
| `fakes.py` | Fake speech-to-text, text-to-speech and Anthropic client |
| `fake_amber_server.py` | A tiny stdio MCP server standing in for amber memory |
| `conftest.py` | Puts this folder on the import path for the fakes |

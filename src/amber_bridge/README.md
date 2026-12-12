# amber_bridge

The bridge that runs on the laptop. A device connects over the protocol in
`../../docs/protocol.md`; the bridge turns its speech into text, asks Claude
(with amber memory tools), and sends text and speech back. Flow and dependency
direction: `../../docs/architecture.md`.

## Files at the package root

| File | Responsible for |
| --- | --- |
| `main.py` | Composition root: builds every concrete adapter and starts the server; `amber-bridge` command |
| `settings.py` | The only reader of environment variables and `secret.json`; validated `Settings` |
| `contracts.py` | Protocols every module talks through: SpeechToText, TextToSpeech, Assistant/Conversation, ToolProvider, DeviceOutput |
| `__main__.py` | `python -m amber_bridge` |

## Modules

| Module | Layer | Responsibility |
| --- | --- | --- |
| `channel/` | Channel | WebSocket server speaking the device protocol; one session per device |
| `conversation/` | Application | One push-to-talk turn: transcribe, answer, speak or buzz |
| `claude/` | Adapter | Assistant contract on the Claude API, with a tool loop |
| `mcp_tools/` | Adapter | ToolProvider contract over MCP servers (amber memory) |
| `speech/` | Adapter | Local Whisper speech-to-text and OS text-to-speech |

Adapters never import each other; they meet only in `main.py`.

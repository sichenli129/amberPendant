# Operations

How to install, run, and schedule the program. What it can do lives in
`../CURRENT_VERSION.md`; how to verify a change lives in `testing.md`.

## Setup

Windows (PowerShell), from the project folder:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

macOS/Linux: `python3 -m venv .venv`, `source .venv/bin/activate`, same
`pip install`.

1. **Claude API access** (separate from a Claude Code or claude.ai login):
   run `ant auth login`, or set `ANTHROPIC_API_KEY`, or copy
   `secret.example.json` to `secret.json` and fill in the key. `secret.json` is
   gitignored and must never be committed or printed.
2. **amber memory:** the amber memory server must be running (it starts at
   logon). Create a token for the pendant yourself, at the console:
   `python -m amber_memory token-new amber-pendant` (in the amberMemory
   folder; agents never run owner commands). Put the token in the user
   environment variable `AMBER_MEMORY_TOKEN`, then copy
   `config/mcp_servers.example.json` to `config/mcp_servers.json`. Without it
   the bridge runs with no memory tools. The bridge has no prompt hook, so
   amber files every memory it writes in the owner's inbox as unverified.
3. The first voice turn downloads the Whisper model (about 150 MB for `base`).

## Run

Two terminals, both with the venv active:

```powershell
amber-bridge                       # terminal 1: the bridge, port 8765
amber-device-sim                   # terminal 2: Enter = start talking, Enter = stop
amber-device-sim --text            # type instead of talking
amber-device-sim --caps mic,button,haptic   # a device with no speaker
```

Windows Firewall may ask to allow Python on private networks; allow it so a
real board can reach the bridge later.

## Configuration

Environment variables, parsed once by `src/amber_bridge/settings.py`:

| Variable | Default | Effect |
| --- | --- | --- |
| `AMBER_MODE` | `assistant` | `captions`: speech-to-text only, no Claude |
| `AMBER_PERSONA` | `config/persona.md` | The prompt that decides what amber is for |
| `AMBER_MCP_CONFIG` | `config/mcp_servers.json` | MCP servers to connect |
| `AMBER_MODEL` | `claude-opus-5-5` | Claude model |
| `AMBER_EFFORT` | `low` | Thinking effort; `low` keeps voice replies fast |
| `AMBER_STT_MODEL` | `base` | Whisper size: `tiny`, `base`, `small`, `medium` |
| `AMBER_STT_LANG` | auto-detect | Force a language, e.g. `en`, `zh` |
| `AMBER_STT_DEVICE` | `cpu` | `cuda` uses an NVIDIA GPU (needs NVIDIA's CUDA 12 cuBLAS/cuDNN installed; falls back to CPU if they are missing), `auto` picks for you |
| `AMBER_TTS` | OS voice | `pyttsx3` (Windows), `say` (macOS), `espeak`, `none` |
| `AMBER_TTS_VOICE` | system default | Voice name or id |
| `AMBER_HOST`, `AMBER_PORT` | `0.0.0.0`, `8765` | Where the bridge listens |

## Scheduled jobs

None.

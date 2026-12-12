# amberPendant

## Blueprint

amberPendant connects AI to physical accessories. The device stays small and
simple: a microphone, a speaker or vibration motor, and a button. A bridge on
the laptop links it to Claude and amber memory. What it will do is still under
discussion, but every AI accessory needs this connection, so amberPendant is
the base for all my other accessory projects.

How it works: the ESP32 core only handles input and output; everything smart
runs on the bridge, which turns speech into text, asks Claude with the
wearer's amber memory as tools, and sends speech, captions, or a buzz back.
Until the hardware exists, a simulator on the laptop plays the device, using
the same protocol the real board will.

```text
 device (simulated now, ESP32 later)        bridge (laptop)
 mic, button, speaker/haptic  ── WebSocket ─>  speech-to-text ─> Claude ─> text-to-speech
                               (docs/protocol.md)                 │
                                                           amber memory (MCP)
```

What works today: `CURRENT_VERSION.md`. Where work stands:
`CURRENT_WORKING_STATUS.md`.

## Navigation map

Follow the map to one area and read that area's `README.md`. Read code only
when the README is not enough. Every top-level directory has a row here.

| Path | Responsible for | Read |
| --- | --- | --- |
| `AGENTS.md` (via `CLAUDE.md`) | Rules for AI agents, documentation triggers | itself |
| `CURRENT_VERSION.md` | What the program can do, at what verification level | itself |
| `CURRENT_WORKING_STATUS.md` | Handoff: current goal, latest verification, next actions | itself |
| `src/amber_bridge/` | The bridge: device link, turn flow, Claude, amber/MCP, speech | `src/amber_bridge/README.md` |
| `src/device_sim/` | Simulated device (laptop mic/speaker, Enter key as button) | `src/device_sim/README.md` |
| `config/` | Persona (what amber is for) and MCP server config | `config/README.md` |
| `hardware/` | Industrial design and electronics: form, enclosure, parts | `hardware/README.md` |
| `tests/` | Automated tests with fakes (no money, no mic) | `tests/README.md` |
| `docs/` | Architecture, protocol, operations, testing, designs, decisions (ADRs) | `docs/README.md` |
| `templates/` | Blank forms for READMEs, designs, ADRs | `templates/README.md` |
| `tools/` | Project maintenance scripts (documentation checker) | `tools/README.md` |
| `.claude/` | Claude Code stop hook and `/handoff` skill | `.claude/skills/handoff/SKILL.md` |
| `pyproject.toml` | Python package, dependencies, `amber-bridge` and `amber-device-sim` commands | `docs/operations.md` |
| `secret.example.json` | Shape of the gitignored `secret.json` | `docs/operations.md` |

## Documentation map

Each fact has one home. Other files link to it and never copy it.

| File | Owns | Never contains |
| --- | --- | --- |
| `README.md` | Blueprint and the navigation map | Setup steps, feature inventories, module internals |
| `AGENTS.md` | Agent rules and documentation triggers | Status, package tree |
| `CLAUDE.md` | Loads `AGENTS.md` for Claude Code | Anything else |
| `CURRENT_VERSION.md` | All implementation status and limitations | Plans, session notes |
| `CURRENT_WORKING_STATUS.md` | Handoff: goal, WIP, blockers, latest verification, next actions | History, feature lists |
| `docs/` | Map in `docs/README.md` | — |
| Area `README.md` | That directory's or module's contract | Implementation status |

General engineering rules: `~/.claude/constitution.md` (not in this repo).

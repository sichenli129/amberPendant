# amberPendant — Agent Rules

Built from vibe-foundation 1.1.0. This is the only always-loaded rule file
(Claude Code loads it through `CLAUDE.md`; Codex and Cursor read it directly).
General rules live in `~/.claude/constitution.md`; this file wins for this
project. Section numbers (§) refer to that constitution.

## Start of every session

1. Read `CURRENT_WORKING_STATUS.md`. It says what to do next.
2. Use `README.md` as a navigation map: go to the area the task touches and
   read that area's `README.md`. Setup and run steps: `docs/operations.md`.
3. Read only the constitution sections the task needs (table at its top).
4. Before changing code: read the owning module README, the exact files you
   will change, their contracts, and their focused tests. Search for call
   sites before opening more files. Do not read the whole repository.
5. Documentation is a map, not proof. Check code and tests when behavior matters.

## Non-negotiable rules

- Dependencies point inward: channels/UI → application → domain contracts.
  Adapters implement contracts. Concrete wiring happens only in
  `src/amber_bridge/main.py`. (§1, §5)
- Never import another module's internals or read its private data. No shared
  mutable globals. (§1, §6)
- Importing a module has no side effects. (§1.6)
- Security and authorization uncertainty fails closed. (§1.8)
- Secrets never enter code, logs, prompts, commits, or fixtures. Each module
  gets only the secrets it needs. (§8)
- The default test command spends no money and touches no real accounts. A
  mock is never field proof. (§11)
- No unrelated cleanup inside a focused change.
- The root `README.md` holds only the blueprint and the maps. Every top-level
  directory and every module has its own `README.md`. No source file over the
  line limit in `tools/check_docs.py`; split by responsibility. (§4, §12)

## Documentation triggers

One home per fact (map: `README.md`). When you do the thing on the left, update
exactly the file on the right in the same change, and nothing else.

| You did this | Update this |
| --- | --- |
| Changed what the program can do, or its verification level | `CURRENT_VERSION.md` |
| Changed a module's public contract, owned data, config, failure behavior, or how to disable it | That module's `README.md` |
| Created a new module/package | Its `README.md`, copied from `templates/module-README.md`; its row in the module list of the directory that holds it; the diagram in `docs/architecture.md` |
| Created a new top-level directory | Its `README.md`; its row in the navigation map of `README.md` |
| Added, removed, or repurposed a file inside a directory whose README lists its files | That directory's `README.md` |
| Changed setup, run commands, or scheduled jobs | `docs/operations.md` |
| Changed dependency direction or a system flow | `docs/architecture.md` |
| Changed how to run tests or verify work | `docs/testing.md` |
| Started designing a new capability | `docs/design/<name>.md` from `templates/design.md` |
| Made a hard-to-reverse choice (storage, framework, protocol, security model) | `docs/decisions/NNNN-<slug>.md` from `templates/adr.md` |
| Added a top-level document | The maps in `README.md` |
| Added a `docs/` entry | The table in `docs/README.md` and the `docs/` row in `README.md` |
| Finished a session of meaningful work | `CURRENT_WORKING_STATUS.md`, via `/handoff` |
| Changed only internals, with no documented behavior affected | Nothing. No churn. |

Never write implementation status ("implemented", "placeholder", "not yet")
anywhere except `CURRENT_VERSION.md`. `tools/check_docs.py` enforces this and
runs automatically when you finish a response.

## Ask first

Discuss with the user before: large or cross-module changes, security or
privacy changes, new external services or dependencies, schema migrations, and
anything hard to reverse.

## Project-specific rules

Add rules that apply only to this project here. Promote constitution TARGETs to
MUST here when the project is ready for them.

amberPendant is a wearable with a microphone, built by two people: Sichen
(software) and an Industrial Design partner (form, enclosure, hardware).

- **The device protocol is a contract between two codebases.** It lives only
  in `docs/protocol.md`. Any change to it needs a new ADR in `docs/decisions/`,
  a bump of `PROTOCOL_VERSION` in `src/amber_bridge/channel/ws_server.py`, and
  the matching change to the simulator (and firmware, once it exists) in the
  same change.
- **The device stays thin.** No API keys, model calls, or memory on the
  device; it does audio in/out, buttons, and feedback (LED, haptic). All
  intelligence and all secrets stay on the bridge.
- **Privacy of bystanders and the wearer.** Raw audio is never written to
  disk, logs, or memory by default; it is dropped once the turn has been
  transcribed. Storing audio or transcripts needs a design doc and an explicit
  user decision. Transcripts may appear in console logs only.
- **Model output is untrusted (§9).** What Claude writes to amber memory comes
  from speech-to-text of a noisy environment; never treat it as verified fact
  about the wearer.
- **What amber is for lives in `config/persona.md`.** Changing the use case
  (assistant, captions, translator, companion) is a config change, not a code
  change, unless a new capability is needed.
- **`hardware/` belongs to the design partner.** Agents may add notes and
  READMEs there but never modify or delete CAD, drawings, or images.
- **Cost:** the default test command never calls the Claude API, opens the
  microphone, or plays audio. Live tests are marked `live` (`docs/testing.md`).
- When a firmware directory is created, add `"firmware/*"` to `MODULE_PARENTS` in
  `tools/check_docs.py` in the same change.

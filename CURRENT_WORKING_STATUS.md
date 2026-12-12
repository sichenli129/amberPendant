# Current Working Status

Last updated: 2026-12-12

Short handoff only. Rewrite sections in place; do not append history (git has
it). Keep under 60 lines.

## Current goal

Run the simulated device and the bridge for real on Sichen's Windows laptop,
with the Claude API and amber memory.

## Work in progress

None.

## Latest verification

2026-12-12, in a Linux container: `python -m pytest` → 6 passed;
`python tools/check_docs.py` → OK. Speech-to-text, text-to-speech and the
Claude API were fakes; the MCP server was a fake amber. Nothing ran against
real services, a real mic or a speaker.

## Blockers

- Claude API access on the laptop (`ant auth login` or an API key).
- The command that starts the amber MCP server, for
  `config/mcp_servers.json`.

## Next actions

1. Install on the laptop and run the tests (`docs/operations.md`,
   `docs/testing.md`).
2. Fill in `config/mcp_servers.json` with the amber command.
3. Run `amber-bridge` and `amber-device-sim --text`, then voice mode.
4. Record a first field test in `CURRENT_VERSION.md`.

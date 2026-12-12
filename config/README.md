# config

Non-secret configuration read by the bridge at start-up (through
`../src/amber_bridge/settings.py`). Secrets go in the gitignored
`secret.json` at the root, never here.

| File | Responsible for |
| --- | --- |
| `persona.md` | Who amber is and what it is for. Swapping this file changes the use case (assistant, captions helper, translator, companion) without code changes. Override with `AMBER_PERSONA`. |
| `mcp_servers.example.json` | Shape of the gitignored `mcp_servers.json`: the MCP servers (amber memory) the bridge connects to, in Claude Code's `mcpServers` format. Tools appear to Claude as `<server>__<tool>`. |

`mcp_servers.json` is machine-specific (it holds local paths and commands), so
it is gitignored. Copy the example and fill it in; see `../docs/operations.md`.

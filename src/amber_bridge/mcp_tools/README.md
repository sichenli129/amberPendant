# mcp_tools

## Responsibility

Implements ToolProvider over MCP servers: starts or connects to each server in
the MCP config, lists its tools, and runs tool calls. This is how amber memory
reaches Claude. It does not decide when tools are used.

## Public contract

- `async with MCPTools(config_path) as tools:`
- `tools.tool_defs`: Claude tool definitions, named `<server>__<tool>`.
- `await tools.call(name, args) -> (text, is_error)`; never raises.

## Components

- `client.py`: `MCPTools`.

## Owned configuration, secrets, and data

Reads the MCP config file (`../../../config/README.md`): stdio servers
(`command`, `args`, `env`) or HTTP servers (`url`). Secrets a server needs
belong in its `env` in the gitignored config, never in code.

## Dependencies

`mcp` (works with SDK 1.x and 2.x field names).

## Failure behavior

A missing config file means no tools. A server that fails to start is logged
and skipped; the bridge still runs. A failing tool call returns its error text
with `is_error`, so Claude can recover.

## Testing

`../../../tests/test_round_trip.py` starts `../../../tests/fake_amber_server.py`
as a real stdio MCP server.

## Disable, replace, remove

Remove the config file to run without tools.

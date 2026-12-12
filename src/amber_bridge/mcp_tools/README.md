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

- `client.py`: `MCPTools`: connects every configured server, lists and routes tools.
- `transports.py`: opens a stdio or streamable-HTTP transport; `${VAR}` expansion.

## Owned configuration, secrets, and data

Reads the MCP config file (`../../../config/README.md`): stdio servers
(`command`, `args`, `env`) or streamable-HTTP servers (`url`, `headers`).
`${VAR}` in args, env values, URLs and headers is filled from the environment,
so tokens (such as amber memory's bearer token) stay in environment variables
and never in a file.

## Dependencies

`mcp` (works with SDK 1.x and 2.x field names).

## Failure behavior

A missing config file means no tools. A server that fails to start, refuses
the token, or names an unset `${VAR}` is logged and skipped (fail closed: a
literal `${VAR}` is never sent); the bridge still runs. A failing tool call returns its error text
with `is_error`, so Claude can recover.

## Testing

`../../../tests/test_round_trip.py` starts `../../../tests/fake_amber_server.py`
as a real stdio MCP server; `../../../tests/test_mcp_tools.py` runs it over HTTP
with a bearer token, a wrong token, and an unset variable.

## Disable, replace, remove

Remove the config file to run without tools.

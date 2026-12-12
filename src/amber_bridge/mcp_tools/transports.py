"""Opens the transport for one MCP server entry: a local stdio program, or a
streamable-HTTP URL with optional headers (e.g. amber memory's bearer token).

`${VAR}` in args, env values, and header values is replaced from the
environment, so tokens live in environment variables, never in the config file.
"""

from __future__ import annotations

import os
import re
from contextlib import AsyncExitStack
from typing import Any

from mcp.client.stdio import StdioServerParameters, stdio_client

_VAR = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")


def expand(value: str) -> str:
    """Replace ${VAR}; an unset variable is an error (fail closed, never send '${X}')."""

    def sub(m: re.Match) -> str:
        if m.group(1) not in os.environ:
            raise KeyError(f"environment variable {m.group(1)} is not set")
        return os.environ[m.group(1)]

    return _VAR.sub(sub, value)


async def open_transport(stack: AsyncExitStack, cfg: dict[str, Any]):
    """Return (read, write) streams for the server; resources close with `stack`."""
    if cfg.get("url"):
        url = expand(cfg["url"])
        headers = {k: expand(v) for k, v in cfg.get("headers", {}).items()}
        try:  # MCP Python SDK 2.x
            from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

            http = await stack.enter_async_context(create_mcp_http_client(headers=headers))
            streams = await stack.enter_async_context(streamable_http_client(url, http_client=http))
        except ImportError:  # SDK 1.x
            from mcp.client.streamable_http import streamablehttp_client

            streams = await stack.enter_async_context(streamablehttp_client(url, headers=headers))
    else:
        params = StdioServerParameters(
            command=expand(cfg["command"]),
            args=[expand(a) for a in cfg.get("args", [])],
            env={**os.environ, **{k: expand(v) for k, v in cfg.get("env", {}).items()}},
        )
        streams = await stack.enter_async_context(stdio_client(params))
    return streams[0], streams[1]

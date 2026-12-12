"""Connects the bridge to MCP servers (amber memory, and anything else later).

Reads mcp_servers.json in the same shape Claude Code uses:

    {"mcpServers": {
        "amber": {"type": "http", "url": "http://127.0.0.1:47330/mcp",
                  "headers": {"Authorization": "Bearer ${AMBER_MEMORY_TOKEN}"}},
        "local": {"command": "python", "args": ["server.py"], "env": {}}
    }}

Every tool a server lists is offered to Claude as `<server>__<tool>`.
"""

from __future__ import annotations

import json
import logging
from contextlib import AsyncExitStack
from pathlib import Path
from typing import Any

from mcp import ClientSession

from amber_bridge.mcp_tools.transports import open_transport

log = logging.getLogger("amber.mcp")


def _field(obj: Any, *names: str) -> Any:
    """MCP SDK 2.x uses snake_case field names, 1.x camelCase: accept both."""
    for n in names:
        v = getattr(obj, n, None)
        if v is not None:
            return v
    return None


class MCPTools:
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self._stack = AsyncExitStack()
        self._sessions: dict[str, ClientSession] = {}
        self._routes: dict[str, tuple[str, str]] = {}  # claude tool name -> (server, mcp tool)
        self.tool_defs: list[dict[str, Any]] = []

    async def __aenter__(self) -> "MCPTools":
        if not self.config_path.exists():
            log.warning("No %s: running without memory tools", self.config_path.name)
            return self
        servers = json.loads(self.config_path.read_text()).get("mcpServers", {})
        for name, cfg in servers.items():
            try:
                await self._connect(name, cfg)
            except Exception as e:  # one broken server shouldn't stop the bridge
                log.error("MCP server %r failed to start: %s", name, e)
        return self

    async def __aexit__(self, *exc) -> None:
        await self._stack.aclose()

    async def _connect(self, name: str, cfg: dict[str, Any]) -> None:
        read, write = await open_transport(self._stack, cfg)
        session = await self._stack.enter_async_context(ClientSession(read, write))
        await session.initialize()
        listed = await session.list_tools()
        self._sessions[name] = session
        for t in listed.tools:
            claude_name = f"{name}__{t.name}"[:64]
            self._routes[claude_name] = (name, t.name)
            self.tool_defs.append(
                {
                    "name": claude_name,
                    "description": (t.description or "")[:1024],
                    "input_schema": _field(t, "input_schema", "inputSchema")
                    or {"type": "object", "properties": {}},
                }
            )
        log.info("MCP %r connected: %s", name, ", ".join(t.name for t in listed.tools))

    async def call(self, claude_name: str, args: dict[str, Any]) -> tuple[str, bool]:
        """Run a tool. Returns (result text, is_error)."""
        if claude_name not in self._routes:
            return f"Unknown tool {claude_name}", True
        server, tool = self._routes[claude_name]
        try:
            result = await self._sessions[server].call_tool(tool, args)
        except Exception as e:
            return f"{type(e).__name__}: {e}", True
        parts = []
        for block in getattr(result, "content", None) or []:
            text = getattr(block, "text", None)
            parts.append(text if text is not None else json.dumps(block.model_dump(), default=str))
        structured = _field(result, "structured_content", "structuredContent")
        if not parts and structured is not None:
            parts.append(json.dumps(structured, default=str))
        return "\n".join(parts) or "(no output)", bool(_field(result, "is_error", "isError"))

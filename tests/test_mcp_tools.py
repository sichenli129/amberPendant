"""MCP adapter over streamable HTTP with a bearer token taken from the
environment, the way the real amber memory server is reached."""

from __future__ import annotations

import asyncio
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from amber_bridge.mcp_tools import MCPTools
from amber_bridge.mcp_tools.transports import expand

HERE = Path(__file__).parent


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def http_amber():
    port = free_port()
    proc = subprocess.Popen([sys.executable, str(HERE / "fake_amber_server.py"), "--http", str(port), "tok123"])
    for _ in range(100):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.1).close()
            break
        except OSError:
            time.sleep(0.1)
    yield port
    proc.terminate()
    proc.wait(10)


def config(tmp_path: Path, port: int) -> Path:
    cfg = tmp_path / "mcp.json"
    cfg.write_text(json.dumps({"mcpServers": {"amber": {
        "type": "http", "url": f"http://127.0.0.1:{port}/mcp",
        "headers": {"Authorization": "Bearer ${TEST_AMBER_TOKEN}"}}}}))
    return cfg


async def list_and_call(cfg: Path):
    async with MCPTools(cfg) as tools:
        names = [t["name"] for t in tools.tool_defs]
        result = await tools.call("amber__recall", {"query": "friend"}) if names else None
        return names, result


def test_http_with_token_from_env(tmp_path, http_amber, monkeypatch):
    monkeypatch.setenv("TEST_AMBER_TOKEN", "tok123")
    names, result = asyncio.run(list_and_call(config(tmp_path, http_amber)))
    assert names == ["amber__recall", "amber__remember"]
    assert result == ("Sichen's friend studies Industrial Design.", False)


def test_wrong_token_means_no_tools(tmp_path, http_amber, monkeypatch):
    monkeypatch.setenv("TEST_AMBER_TOKEN", "wrong")
    names, _ = asyncio.run(list_and_call(config(tmp_path, http_amber)))
    assert names == []


def test_unset_variable_fails_closed(monkeypatch):
    monkeypatch.delenv("TEST_AMBER_TOKEN", raising=False)
    with pytest.raises(KeyError):
        expand("Bearer ${TEST_AMBER_TOKEN}")

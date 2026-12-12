"""A tiny stdio MCP server standing in for amber memory in tests."""

from mcp.server.mcpserver import MCPServer

app = MCPServer("amber")


@app.tool()
def recall(query: str) -> str:
    """Search memories."""
    return "Sichen's friend studies Industrial Design."


@app.tool()
def remember(text: str) -> str:
    """Save a memory."""
    return "saved"


def serve_http(port: int, token: str) -> None:
    """Streamable HTTP like the real amber server: refuses a missing/wrong token."""
    import uvicorn

    inner = app.streamable_http_app()

    async def guarded(scope, receive, send):
        if scope["type"] == "http":
            auth = dict(scope["headers"]).get(b"authorization", b"").decode()
            if auth != f"Bearer {token}":
                await send({"type": "http.response.start", "status": 401, "headers": []})
                await send({"type": "http.response.body", "body": b"unauthorized"})
                return
        await inner(scope, receive, send)

    uvicorn.run(guarded, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 4 and sys.argv[1] == "--http":
        serve_http(int(sys.argv[2]), sys.argv[3])
    else:
        app.run()

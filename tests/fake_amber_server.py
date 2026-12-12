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


if __name__ == "__main__":
    app.run()

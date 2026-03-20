import os

from mcp.server.fastmcp import FastMCP

from config import load_settings
from tools import register_tools


settings = load_settings()
# server mode
mcp = FastMCP(
    "whoop-mcp-server",
    host=os.getenv("HOST", "0.0.0.0"),
    port=int(os.getenv("PORT", "8000")),
)
register_tools(mcp, settings)


if __name__ == "__main__":
    # server mode for cloud deployment
    transport = os.getenv("MCP_TRANSPORT", "streamable-http").strip() or "streamable-http"
    mount_path = os.getenv("MCP_MOUNT_PATH")
    mcp.run(transport=transport, mount_path=mount_path)

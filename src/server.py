from mcp.server.fastmcp import FastMCP

from config import load_settings
from tools import register_tools


settings = load_settings()
mcp = FastMCP("whoop-mcp-server")
register_tools(mcp, settings)


if __name__ == "__main__":
    mcp.run()

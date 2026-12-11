
from mcp.server import MCPServer

from instapilot.tools.account import register_account_tools
from instapilot.tools.analytics import register_analytics_tools
from instapilot.tools.comments import register_comment_tools
from instapilot.tools.publishing import register_publishing_tools
from instapilot.tools.scheduling import register_scheduling_tools


# Initialize InstaPilot MCP server
mcp = MCPServer("InstaPilot MCP")


# Register tools
register_account_tools(mcp)
register_analytics_tools(mcp)
register_comment_tools(mcp)
register_publishing_tools(mcp)
register_scheduling_tools(mcp)


@mcp.tool()
def get_server_status() -> dict[str, str]:
    """Check the current status of the InstaPilot MCP server."""
    return {
        "server": "InstaPilot MCP",
        "status": "running",
        "version": "0.1.0",
        "stage": "M2 - Basic MCP Server"
    }


if __name__ == "__main__":
    mcp.run()

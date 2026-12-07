
from mcp.server import MCPServer
from instapilot.instagram.client import InstagramClient


def register_account_tools(mcp: MCPServer):
    """
    Register Instagram account-related tools.
    """

    @mcp.tool()
    def get_profile_info() -> dict:
        """
        Retrieve real Instagram professional account information
        through the Meta Graph API.
        """
        client = InstagramClient()
        return client.get_profile()
    
    
    
    @mcp.tool()
    def get_recent_posts(limit: int = 5) -> list[dict]:
        """
        Retrieve recent Instagram posts and Reels
        from the connected professional account.
        """
        client = InstagramClient()
        return client.get_recent_media(limit=limit)

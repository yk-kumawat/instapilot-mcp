
from instapilot.instagram.client import AccountClient


def register_account_tools(mcp):

    @mcp.tool()
    def get_profile_info() -> dict:
        """
        Retrieve real Instagram professional account information
        through the Meta Graph API.
        """
        client = AccountClient()
        return client.get_profile()

    @mcp.tool()
    def get_recent_posts(limit: int = 5) -> list[dict]:
        """
        Retrieve recent Instagram posts and Reels
        from the connected professional account.
        """
        client = AccountClient()
        return client.get_recent_media(limit=limit)

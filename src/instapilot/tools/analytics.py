
from instapilot.instagram.client import InstagramClient


def register_analytics_tools(mcp):

    @mcp.tool()
    def get_account_insights() -> list[dict]:
        """
        Retrieve Instagram account-level analytics,
        including reach, views, engagement and interactions.
        """
        client = InstagramClient()
        return client.get_account_insights()

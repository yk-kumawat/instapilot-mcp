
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


    @mcp.tool()
    def get_media_insights(media_id: str) -> list[dict]:
        """
        Retrieve performance insights for an individual
        Instagram post or Reel using its media ID.
        """
        client = InstagramClient()
        return client.get_media_insights(media_id=media_id)



    
    @mcp.tool()
    def compare_media_performance(
        media_ids: list[str]
    ) -> dict:
        """
        Compare Instagram posts using reach, views,
        interactions, engagement rates and rankings.
        """
        client = InstagramClient()
        return client.compare_media_performance(
            media_ids=media_ids
        )

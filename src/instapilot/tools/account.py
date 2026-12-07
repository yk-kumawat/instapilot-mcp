
from mcp.server import MCPServer


def register_account_tools(mcp: MCPServer):
    """
    Register Instagram account-related tools.
    """

    @mcp.tool()
    def get_profile_info() -> dict:
        """
        Retrieve Instagram professional account information.
        Currently returns mock data for development.
        """
        return {
            "username": "flluxplay",
            "name": "FlluxPlay",
            "account_type": "BUSINESS",
            "platform": "Instagram",
            "followers_count": 0,
            "following_count": 0,
            "media_count": 0,
            "status": "mock_data"
        }
    
    
    @mcp.tool()
    def get_recent_posts(limit: int = 5) -> list[dict]:
        """
        Retrieve recent Instagram posts and Reels.
        Currently returns mock data for development.
        """
        mock_posts = [
            {
                "id": "post_001",
                "caption": "Welcome to FlluxPlay!",
                "media_type": "IMAGE",
                "like_count": 25,
                "comments_count": 3
            },
            {
                "id": "post_002",
                "caption": "Our latest gaming highlights!",
                "media_type": "VIDEO",
                "like_count": 42,
                "comments_count": 7
            }
        ]

        return mock_posts[:limit]


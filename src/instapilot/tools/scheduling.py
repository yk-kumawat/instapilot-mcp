
from instapilot.config import get_settings
from instapilot.scheduling.client import SchedulingClient


def handle_scheduling_error(exc: Exception) -> dict:
    """Convert scheduling exceptions into structured responses."""

    return {
        "success": False,
        "error_type": type(exc).__name__,
        "error": str(exc)
    }


def register_scheduling_tools(mcp):

    def get_scheduling_client():
        settings = get_settings()

        return SchedulingClient(
            base_url=settings.worker_api_url,
            api_secret=settings.worker_api_secret
        )

    @mcp.tool()
    def list_scheduled_posts() -> dict:
        """
        Retrieve all scheduled Instagram posts.
        """

        try:
            client = get_scheduling_client()

            return client.get_scheduled_posts()

        except Exception as exc:
            return handle_scheduling_error(exc)

    @mcp.tool()
    def schedule_instagram_post(
        media_type: str,
        media_url: str,
        scheduled_at: str,
        caption: str = "",
        share_to_feed: bool = True
    ) -> dict:
        """
        Schedule an Instagram image or Reel for publishing.
        """

        try:
            client = get_scheduling_client()

            return client.create_scheduled_post(
                media_type=media_type,
                media_url=media_url,
                scheduled_at=scheduled_at,
                caption=caption,
                share_to_feed=share_to_feed
            )

        except Exception as exc:
            return handle_scheduling_error(exc)

    @mcp.tool()
    def update_scheduled_post(
        post_id: str,
        updates: dict
    ) -> dict:
        """
        Update an existing pending scheduled post.
        """

        try:
            client = get_scheduling_client()

            return client.update_scheduled_post(
                post_id=post_id,
                updates=updates
            )

        except Exception as exc:
            return handle_scheduling_error(exc)

    @mcp.tool()
    def cancel_scheduled_post(
        post_id: str
    ) -> dict:
        """
        Cancel an existing pending scheduled post.
        """

        try:
            client = get_scheduling_client()

            return client.cancel_scheduled_post(
                post_id=post_id
            )

        except Exception as exc:
            return handle_scheduling_error(exc)

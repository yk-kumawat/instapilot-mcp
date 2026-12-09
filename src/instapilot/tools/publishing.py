
from instapilot.instagram.client import PublishingClient


def register_publishing_tools(mcp):

    @mcp.tool()
    def create_image_container(
        image_url: str,
        caption: str = ""
    ) -> dict:
        """
        Create an Instagram image media container.
        This does not publish the post.
        """
        client = PublishingClient()
        return client.create_image_container(
            image_url=image_url,
            caption=caption
        )


    @mcp.tool()
    def create_reel_container(
        video_url: str,
        caption: str = "",
        share_to_feed: bool = True
    ) -> dict:
        """
        Create an Instagram Reel media container.
        This does not publish the Reel.
        """
        client = PublishingClient()
        return client.create_reel_container(
            video_url=video_url,
            caption=caption,
            share_to_feed=share_to_feed
        )

    @mcp.tool()
    def get_container_status(
        creation_id: str
    ) -> dict:
        """
        Check the processing status of an Instagram
        image or Reel media container.
        """
        client = PublishingClient()
        return client.get_container_status(
            creation_id=creation_id
        )



    @mcp.tool()
    def publish_media(
        creation_id: str
    ) -> dict:
        """
        Publish a previously created Instagram media container.
        This action publishes content to Instagram.
        """
        client = PublishingClient()
        return client.publish_media(
            creation_id=creation_id
        )
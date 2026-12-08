
from instapilot.instagram.client import InstagramClient


def register_comment_tools(mcp):

    @mcp.tool()
    def get_media_comments(
        media_id: str,
        limit: int = 50
    ) -> list[dict]:
        """
        Retrieve comments from an Instagram post or Reel,
        including comment ID, text, username and timestamp.
        """
        client = InstagramClient()
        return client.get_media_comments(
            media_id=media_id,
            limit=limit
        )


    @mcp.tool()
    def get_unanswered_comments(
        media_id: str,
        limit: int = 50
    ) -> list[dict]:
        """
        Find comments on an Instagram post or Reel
        that have not received a reply from our account.
        """
        client = InstagramClient()
        return client.get_unanswered_comments(
            media_id=media_id,
            limit=limit
        )



    @mcp.tool()
    def reply_to_comment(
        comment_id: str,
        message: str
    ) -> dict:
        """
        Reply to an Instagram comment using the connected account.
        This action publishes the reply immediately when invoked.
        """
        client = InstagramClient()
        return client.reply_to_comment(
            comment_id=comment_id,
            message=message
        )

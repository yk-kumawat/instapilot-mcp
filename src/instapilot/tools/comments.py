
from instapilot.instagram.client import CommentsClient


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
        client = CommentsClient()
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
        Find comments that have not received a reply
        from our connected Instagram account.
        """
        client = CommentsClient()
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
        Publish a reply to an Instagram comment.
        This action publishes immediately when invoked.
        """
        client = CommentsClient()
        return client.reply_to_comment(
            comment_id=comment_id,
            message=message
        )

    @mcp.tool()
    def analyze_media_comments(
        media_id: str,
        limit: int = 50
    ) -> dict:
        """
        Analyze Instagram comments and identify unanswered ones.
        """
        client = CommentsClient()
        return client.analyze_media_comments(
            media_id=media_id,
            limit=limit
        )

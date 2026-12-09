
from instapilot.instagram.client.client import InstagramClient, InstagramAPIError


class CommentsClient(InstagramClient):
    """Handle Instagram comments, replies and comment analysis."""

    def get_media_comments(
        self,
        media_id: str,
        limit: int = 50
    ) -> list[dict]:
        """Retrieve comments on an Instagram post or Reel."""

        if not isinstance(media_id, str):
            raise ValueError("Media ID must be a string.")
        
        if not media_id.strip():
            raise ValueError("Media ID cannot be empty.")
        
        media_id = media_id.strip()
        
        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or not 1 <= limit <= 100
        ):
            raise ValueError("Limit must be between 1 and 100.")

        result = self._request(
            method="GET",
            endpoint=f"/{media_id}/comments",
            params={
                "fields": "id,text,username,timestamp",
                "limit": limit
            }
        )

        return result.get("data", [])
    
    
    def _find_unanswered_comments(
        self,
        comments: list[dict]
    ) -> list[dict]:
        """Identify comments without a reply from our account."""

        profile = self._request(
            method="GET",
            endpoint=f"/{self.instagram_user_id}",
            params={"fields": "username"}
        )

        own_username = profile.get("username", "").casefold()

        if not own_username:
            raise InstagramAPIError(
                "Could not identify the connected Instagram account."
            )

        unanswered = []

        for comment in comments:
            comment_id = comment.get("id")

            if not comment_id:
                continue

            params = {
                "fields": "id,text,username,timestamp,from,parent_id",
                "limit": 100
            }

            own_reply_found = False

            while True:
                result = self._request(
                    method="GET",
                    endpoint=f"/{comment_id}/replies",
                    params=params
                )

                for reply in result.get("data", []):
                    author = reply.get("from") or {}

                    reply_username = (
                        author.get("username")
                        or reply.get("username")
                        or ""
                    )

                    if reply_username.casefold() == own_username:
                        own_reply_found = True
                        break

                if own_reply_found:
                    break

                paging = result.get("paging", {})
                after = paging.get("cursors", {}).get("after")

                if not after or not paging.get("next"):
                    break

                params["after"] = after

            if not own_reply_found:
                unanswered.append(comment)

        return unanswered
    

    def get_unanswered_comments(
        self,
        media_id: str,
        limit: int = 50
    ) -> list[dict]:
        """Find comments without a reply from our account."""

        if not isinstance(media_id, str):
            raise ValueError("Media ID must be a string.")

        if not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        media_id = media_id.strip()
    
        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or not 1 <= limit <= 100
        ):
            raise ValueError("Limit must be between 1 and 100.")

        comments = self.get_media_comments(
            media_id=media_id,
            limit=limit
        )

        return self._find_unanswered_comments(comments)

    def reply_to_comment(
        self,
        comment_id: str,
        message: str
    ) -> dict:
        """Publish a reply to an Instagram comment."""

        if not isinstance(comment_id, str):
            raise ValueError("Comment ID must be a string.")

        if not comment_id.strip():
            raise ValueError("Comment ID cannot be empty.")

        comment_id = comment_id.strip()

        if not isinstance(message, str):
            raise ValueError("Reply message must be a string.")

        if not message.strip():
            raise ValueError("Reply message cannot be empty.")

        message = message.strip()

        result = self._request(
            method="POST",
            endpoint=f"/{comment_id}/replies",
            data={"message": message}
        )

        return {
            "success": True,
            "comment_id": comment_id,
            "reply": message,
            "response": result
        }

    def analyze_media_comments(
        self,
        media_id: str,
        limit: int = 50
    ) -> dict:
        """Analyze comments and identify unanswered ones."""

        comments = self.get_media_comments(
            media_id=media_id,
            limit=limit
        )

        unanswered = self._find_unanswered_comments(comments)

        total_comments = len(comments)
        unanswered_count = len(unanswered)

        return {
            "media_id": media_id.strip(),
            "total_comments": total_comments,
            "answered_comments": total_comments - unanswered_count,
            "unanswered_comments": unanswered_count,
            "unanswered": unanswered
        }


from instapilot.instagram.client.client import InstagramClient


class AccountClient(InstagramClient):
    """Handle Instagram account information and media."""

    def get_profile(self) -> dict:
        """Retrieve the connected Instagram professional account."""

        return self._request(
            method="GET",
            endpoint=f"/{self.instagram_user_id}",
            params={
                "fields": "id,username,media_count"
            }
        )

    def get_recent_media(self, limit: int = 5) -> list[dict]:
        """Retrieve recent Instagram posts and Reels."""

        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or not 1 <= limit <= 100
        ):
            raise ValueError("Limit must be an integer between 1 and 100.")

        result = self._request(
            method="GET",
            endpoint=f"/{self.instagram_user_id}/media",
            params={
                "fields": (
                    "id,caption,media_type,media_url,"
                    "permalink,timestamp,thumbnail_url"
                ),
                "limit": limit
            }
        )

        return result.get("data", [])


import httpx

from instapilot.config import get_settings


class InstagramAPIError(Exception):
    """Raised when the Meta Instagram API returns an error."""


class InstagramClient:
    def __init__(self):
        settings = get_settings()

        self.access_token = settings.instagram_access_token
        self.instagram_user_id = settings.instagram_user_id
        self.base_url = (
            f"https://graph.facebook.com/"
            f"{settings.meta_graph_api_version}"
        )

    def get_profile(self) -> dict:
        """Retrieve the connected Instagram professional account."""

        url = f"{self.base_url}/{self.instagram_user_id}"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "fields": "id,username,media_count"
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc

    
    def get_recent_media(self, limit: int = 5) -> list[dict]:
        """Retrieve recent Instagram posts and Reels."""

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        url = f"{self.base_url}/{self.instagram_user_id}/media"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "fields": (
                "id,caption,media_type,media_url,"
                "permalink,timestamp,thumbnail_url"
            ),
            "limit": limit,
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc



    def get_account_insights(self) -> list[dict]:
        """Retrieve account-level Instagram insights."""

        url = f"{self.base_url}/{self.instagram_user_id}/insights"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "metric": (
                "reach,views,accounts_engaged,total_interactions"
            ),
            "period": "day",
            "metric_type": "total_value",
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc



    def get_media_insights(self, media_id: str) -> list[dict]:
        """Retrieve insights for an individual Instagram post or Reel."""

        if not media_id or not media_id.strip():
            raise ValueError("Media ID cannot be empty.")

        url = f"{self.base_url}/{media_id}/insights"

        headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

        params = {
            "metric": "reach,views,total_interactions",
        }

        try:
            response = httpx.get(
                url,
                headers=headers,
                params=params,
                timeout=30.0,
            )

            data = response.json()

            if response.is_error:
                error = data.get("error", {})
                message = error.get(
                    "message", "Unknown Meta API error"
                )
                raise InstagramAPIError(message)

            return data.get("data", [])

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc

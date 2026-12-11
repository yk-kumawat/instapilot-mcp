
from urllib.parse import quote, urlsplit

import httpx


class SchedulingAPIError(Exception):
    """Raised when the Cloudflare Scheduling API returns an error."""


class SchedulingClient:
    """Communicate with the InstaPilot Cloudflare Worker API."""

    def __init__(
        self,
        base_url: str,
        api_secret: str,
        timeout: float = 30.0
    ):
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("Worker API URL cannot be empty.")

        if not isinstance(api_secret, str) or not api_secret.strip():
            raise ValueError("Worker API secret cannot be empty.")

        parsed_url = urlsplit(base_url)

        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            raise ValueError("Worker API URL must be a valid HTTP(S) URL.")

        self.base_url = base_url.rstrip("/")
        self.api_secret = api_secret
        self.timeout = timeout

    def _request(
        self,
        method: str,
        endpoint: str,
        json_data: dict | None = None
    ) -> dict:
        """Send an HTTP request to the Cloudflare Worker."""

        url = f"{self.base_url}{endpoint}"

        try:
            response = httpx.request(
                method=method,
                url=url,
                json=json_data,
                headers={
                    "Authorization": f"Bearer {self.api_secret}"
                },
                timeout=self.timeout
            )

        except httpx.RequestError as error:
            raise SchedulingAPIError(
                f"Unable to connect to Scheduling API: {error}"
            ) from error

        try:
            data = response.json()

        except ValueError as error:
            raise SchedulingAPIError(
                "Scheduling API returned an invalid JSON response."
            ) from error

        if response.is_error or (
            isinstance(data, dict) and data.get("success") is False
        ):
            message = (
                data.get("error", "Unknown API error")
                if isinstance(data, dict)
                else "Unknown API error"
            )

            raise SchedulingAPIError(
                f"Scheduling API error ({response.status_code}): {message}"
            )

        if not isinstance(data, dict):
            raise SchedulingAPIError(
                "Scheduling API returned an unexpected response."
            )

        return data

    def get_scheduled_posts(self) -> dict:
        """Retrieve scheduled posts."""

        return self._request(
            method="GET",
            endpoint="/api/scheduled-posts"
        )

    def create_scheduled_post(
        self,
        media_type: str,
        media_url: str,
        scheduled_at: str,
        caption: str = "",
        share_to_feed: bool = True
    ) -> dict:
        """Create a scheduled post."""

        return self._request(
            method="POST",
            endpoint="/api/scheduled-posts",
            json_data={
                "media_type": media_type,
                "media_url": media_url,
                "caption": caption,
                "scheduled_at": scheduled_at,
                "share_to_feed": share_to_feed
            }
        )

    def update_scheduled_post(
        self,
        post_id: str,
        updates: dict
    ) -> dict:
        """Update an existing scheduled post."""

        if not isinstance(post_id, str) or not post_id.strip():
            raise ValueError("Post ID cannot be empty.")

        return self._request(
            method="PUT",
            endpoint=f"/api/scheduled-posts/{quote(post_id, safe='')}",
            json_data=updates
        )

    def cancel_scheduled_post(self, post_id: str) -> dict:
        """Cancel an existing scheduled post."""

        if not isinstance(post_id, str) or not post_id.strip():
            raise ValueError("Post ID cannot be empty.")

        return self._request(
            method="DELETE",
            endpoint=f"/api/scheduled-posts/{quote(post_id, safe='')}"
        )


import httpx

from instapilot.config import get_settings


class InstagramAPIError(Exception):
    """Raised when the Meta Instagram API returns an error."""


class InstagramClient:
    """Base client for communicating with the Meta Graph API."""

    def __init__(self):
        settings = get_settings()

        self.access_token = settings.instagram_access_token
        self.instagram_user_id = settings.instagram_user_id

        self.base_url = (
            f"https://graph.facebook.com/"
            f"{settings.meta_graph_api_version}"
        )

        self.headers = {
            "Authorization": f"Bearer {self.access_token}"
        }

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
        data: dict | None = None
    ) -> dict:
        """Send a request to the Meta Graph API."""

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = httpx.request(
                method=method,
                url=url,
                headers=self.headers,
                params=params,
                data=data,
                timeout=30.0
            )

        except httpx.TimeoutException as exc:
            raise InstagramAPIError(
                "Meta API request timed out."
            ) from exc

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc

        try:
            result = response.json()

        except ValueError as exc:
            raise InstagramAPIError(
                "Meta API returned an invalid JSON response."
            ) from exc

        if not isinstance(result, dict):
            raise InstagramAPIError(
                "Meta API returned an unexpected response format."
            )

        if response.is_error:
            error = result.get("error", {})

            if isinstance(error, dict):
                message = error.get(
                    "message",
                    "Unknown Meta API error"
                )
            else:
                message = "Unknown Meta API error"

            raise InstagramAPIError(
                f"Meta API error ({response.status_code}): {message}"
            )

        return result

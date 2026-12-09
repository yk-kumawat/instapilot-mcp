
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

            result = response.json()

            if response.is_error:
                error = result.get("error", {})

                raise InstagramAPIError(
                    error.get(
                        "message",
                        "Unknown Meta API error"
                    )
                )

            return result

        except httpx.RequestError as exc:
            raise InstagramAPIError(
                f"Could not connect to Meta API: {exc}"
            ) from exc


from instapilot.instagram.client.client import InstagramClient


class PublishingClient(InstagramClient):
    """Handle Instagram content publishing."""

    def create_image_container(
        self,
        image_url: str,
        caption: str = ""
    ) -> dict:
        """Create an image media container."""

        if not image_url or not image_url.strip():
            raise ValueError("Image URL cannot be empty.")

        if not image_url.startswith(("https://", "http://")):
            raise ValueError("Image URL must be a valid HTTP(S) URL.")

        return self._request(
            method="POST",
            endpoint=f"/{self.instagram_user_id}/media",
            data={
                "image_url": image_url.strip(),
                "caption": caption
            }
        )


    def create_reel_container(
        self,
        video_url: str,
        caption: str = "",
        share_to_feed: bool = True
    ) -> dict:
        """Create an Instagram Reel media container."""

        if not video_url or not video_url.strip():
            raise ValueError("Video URL cannot be empty.")

        if not video_url.startswith("https://"):
            raise ValueError(
                "Video URL must use HTTPS."
            )

        return self._request(
            method="POST",
            endpoint=f"/{self.instagram_user_id}/media",
            data={
                "media_type": "REELS",
                "video_url": video_url.strip(),
                "caption": caption,
                "share_to_feed": share_to_feed
            }
        )



    def get_container_status(
        self,
        creation_id: str
    ) -> dict:
        """Check the processing status of a media container."""

        if not creation_id or not creation_id.strip():
            raise ValueError("Creation ID cannot be empty.")

        return self._request(
            method="GET",
            endpoint=f"/{creation_id}",
            params={
                "fields": "id,status_code,status"
            }
        )
        
        
        

    def publish_media(
        self,
        creation_id: str
    ) -> dict:
        """Publish a media container only after processing is complete."""

        if not creation_id or not creation_id.strip():
            return {
                "success": False,
                "error": "Creation ID cannot be empty."
            }

        try:
            creation_id = creation_id.strip()

            status = self.get_container_status(creation_id)
            status_code = status.get("status_code")

            if status_code != "FINISHED":
                return {
                    "success": False,
                    "message": "Media cannot be published.",
                    "current_status": status_code or "UNKNOWN",
                    "container_details": status
                }

            result = self._request(
                method="POST",
                endpoint=f"/{self.instagram_user_id}/media_publish",
                data={"creation_id": creation_id}
            )

            return {
                "success": True,
                "message": "Media published successfully.",
                "result": result
            }

        except Exception as exc:
            return {
                "success": False,
                "error_type": type(exc).__name__,
                "error": str(exc)
            }

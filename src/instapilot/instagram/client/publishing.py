
from urllib.parse import urlsplit

from instapilot.instagram.client.client import InstagramClient


class PublishingClient(InstagramClient):
    """Handle Instagram content publishing."""
    
    def create_image_container(
		self,
		image_url: str,
		caption: str = ""
	) -> dict:
        """Create an image media container."""

        if not isinstance(image_url, str):
            raise ValueError("Image URL must be a string.")

        image_url = image_url.strip()

        if not image_url:
            raise ValueError("Image URL cannot be empty.")

        parsed_url = urlsplit(image_url)

        if (
			parsed_url.scheme not in ("https", "http")
			or not parsed_url.netloc
			or not parsed_url.hostname
		):
            raise ValueError("Image URL must be a valid HTTP(S) URL.")

        if not isinstance(caption, str):
            raise ValueError("Caption must be a string.")

        return self._request(
			method="POST",
			endpoint=f"/{self.instagram_user_id}/media",
			data={
				"image_url": image_url,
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

        if not isinstance(video_url, str):
            raise ValueError("Video URL must be a string.")

        video_url = video_url.strip()

        if not video_url:
            raise ValueError("Video URL cannot be empty.")

        parsed_url = urlsplit(video_url)

        if (
			parsed_url.scheme != "https"
			or not parsed_url.netloc
			or not parsed_url.hostname
		):
            raise ValueError("Video URL must be a valid HTTPS URL.")
    
        if not isinstance(caption, str):
            raise ValueError("Caption must be a string.")

        if not isinstance(share_to_feed, bool):
            raise ValueError("share_to_feed must be a boolean.")

        return self._request(
			method="POST",
			endpoint=f"/{self.instagram_user_id}/media",
			data={
				"media_type": "REELS",
				"video_url": video_url,
				"caption": caption,
				"share_to_feed": share_to_feed
			}
		)



    def get_container_status(
		self,
		creation_id: str
	) -> dict:
        """Check the processing status of a media container."""

        if not isinstance(creation_id, str):
            raise ValueError("Creation ID must be a string.")

        creation_id = creation_id.strip()

        if not creation_id:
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

        if not isinstance(creation_id, str):
            return {
				"success": False,
				"error": "Creation ID must be a string."
			}

        creation_id = creation_id.strip()

        if not creation_id:
            return {
				"success": False,
                "error_type": "ValueError",
				"error": "Creation ID cannot be empty."
			}

        try:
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
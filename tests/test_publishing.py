
from instapilot.instagram.client import PublishingClient


def create_test_client():
    """Create a client without loading real Instagram credentials."""
    return PublishingClient.__new__(PublishingClient)


def test_publish_finished_container(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    monkeypatch.setattr(
        client,
        "get_container_status",
        lambda creation_id: {
            "id": creation_id,
            "status_code": "FINISHED"
        }
    )

    def mock_request(**kwargs):
        return {"id": "published_media_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.publish_media("container_123")

    assert result["success"] is True
    assert result["result"]["id"] == "published_media_123"


def test_reject_published_container(monkeypatch):
    client = create_test_client()

    monkeypatch.setattr(
        client,
        "get_container_status",
        lambda creation_id: {
            "id": creation_id,
            "status_code": "PUBLISHED"
        }
    )

    result = client.publish_media("container_123")

    assert result["success"] is False
    assert result["current_status"] == "PUBLISHED"


def test_reject_in_progress_container(monkeypatch):
    client = create_test_client()

    monkeypatch.setattr(
        client,
        "get_container_status",
        lambda creation_id: {
            "id": creation_id,
            "status_code": "IN_PROGRESS"
        }
    )

    result = client.publish_media("container_123")

    assert result["success"] is False
    assert result["current_status"] == "IN_PROGRESS"


def test_reject_empty_creation_id():
    client = create_test_client()

    result = client.publish_media("")

    assert result["success"] is False
    assert result["error"] == "Creation ID cannot be empty."

def test_create_image_container_success(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_request(**kwargs):
        assert kwargs["method"] == "POST"
        assert kwargs["endpoint"] == "/test_user_id/media"
        assert kwargs["data"]["image_url"] == (
            "https://example.com/image.jpg"
        )
        return {"id": "container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.create_image_container(
        "https://example.com/image.jpg"
    )

    assert result["id"] == "container_123"


def test_create_image_container_strips_url(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_request(**kwargs):
        assert kwargs["data"]["image_url"] == (
            "https://example.com/image.jpg"
        )
        return {"id": "container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    client.create_image_container(
        "  https://example.com/image.jpg  "
    )


def test_create_image_container_rejects_invalid_url_type():
    client = create_test_client()

    invalid_urls = [123, None, True, 5.5]

    for image_url in invalid_urls:
        try:
            client.create_image_container(image_url)
            assert False, f"Expected ValueError for {image_url!r}"
        except ValueError as exc:
            assert str(exc) == "Image URL must be a string."


def test_create_image_container_rejects_empty_url():
    client = create_test_client()

    invalid_urls = ["", "   "]

    for image_url in invalid_urls:
        try:
            client.create_image_container(image_url)
            assert False, "Expected ValueError for empty URL"
        except ValueError as exc:
            assert str(exc) == "Image URL cannot be empty."


def test_create_image_container_rejects_invalid_url():
    client = create_test_client()

    invalid_urls = [
        "ftp://example.com/image.jpg",
        "example.com/image.jpg",
        "https://",
        "https:///image.jpg"
    ]

    for image_url in invalid_urls:
        try:
            client.create_image_container(image_url)
            assert False, f"Expected ValueError for {image_url!r}"
        except ValueError as exc:
            assert str(exc) == (
                "Image URL must be a valid HTTP(S) URL."
            )


def test_create_image_container_rejects_invalid_caption():
    client = create_test_client()

    invalid_captions = [123, None, True, 5.5]

    for caption in invalid_captions:
        try:
            client.create_image_container(
                "https://example.com/image.jpg",
                caption
            )
            assert False, f"Expected ValueError for {caption!r}"
        except ValueError as exc:
            assert str(exc) == "Caption must be a string."
            

def test_create_reel_container_success(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_request(**kwargs):
        assert kwargs["method"] == "POST"
        assert kwargs["endpoint"] == "/test_user_id/media"
        assert kwargs["data"] == {
            "media_type": "REELS",
            "video_url": "https://example.com/video.mp4",
            "caption": "Test Reel",
            "share_to_feed": True
        }
        return {"id": "reel_container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.create_reel_container(
        "https://example.com/video.mp4",
        caption="Test Reel"
    )

    assert result["id"] == "reel_container_123"


def test_create_reel_container_strips_url(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_request(**kwargs):
        assert kwargs["data"]["video_url"] == (
            "https://example.com/video.mp4"
        )
        return {"id": "reel_container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    client.create_reel_container(
        "  https://example.com/video.mp4  "
    )


def test_create_reel_container_rejects_invalid_url_type():
    client = create_test_client()

    invalid_urls = [123, None, True, 5.5]

    for video_url in invalid_urls:
        try:
            client.create_reel_container(video_url)
            assert False, f"Expected ValueError for {video_url!r}"
        except ValueError as exc:
            assert str(exc) == "Video URL must be a string."


def test_create_reel_container_rejects_empty_url():
    client = create_test_client()

    invalid_urls = ["", "   "]

    for video_url in invalid_urls:
        try:
            client.create_reel_container(video_url)
            assert False, "Expected ValueError for empty URL"
        except ValueError as exc:
            assert str(exc) == "Video URL cannot be empty."


def test_create_reel_container_rejects_invalid_url():
    client = create_test_client()

    invalid_urls = [
        "http://example.com/video.mp4",
        "ftp://example.com/video.mp4",
        "example.com/video.mp4",
        "https://",
        "https:///video.mp4"
    ]

    for video_url in invalid_urls:
        try:
            client.create_reel_container(video_url)
            assert False, f"Expected ValueError for {video_url!r}"
        except ValueError as exc:
            assert str(exc) == "Video URL must be a valid HTTPS URL."


def test_create_reel_container_rejects_invalid_caption():
    client = create_test_client()

    invalid_captions = [123, None, True, 5.5]

    for caption in invalid_captions:
        try:
            client.create_reel_container(
                "https://example.com/video.mp4",
                caption=caption
            )
            assert False, f"Expected ValueError for {caption!r}"
        except ValueError as exc:
            assert str(exc) == "Caption must be a string."


def test_create_reel_container_rejects_invalid_share_to_feed():
    client = create_test_client()

    invalid_values = [1, 0, "True", "False", None]

    for value in invalid_values:
        try:
            client.create_reel_container(
                "https://example.com/video.mp4",
                share_to_feed=value
            )
            assert False, f"Expected ValueError for {value!r}"
        except ValueError as exc:
            assert str(exc) == "share_to_feed must be a boolean."


def test_create_reel_container_accepts_false_share_to_feed(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_request(**kwargs):
        assert kwargs["data"]["share_to_feed"] is False
        return {"id": "reel_container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.create_reel_container(
        "https://example.com/video.mp4",
        share_to_feed=False
    )

    assert result["id"] == "reel_container_123"
    


def test_get_container_status_success(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        assert kwargs["method"] == "GET"
        assert kwargs["endpoint"] == "/container_123"
        assert kwargs["params"] == {
            "fields": "id,status_code,status"
        }
        return {
            "id": "container_123",
            "status_code": "FINISHED",
            "status": "Finished"
        }

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.get_container_status("container_123")

    assert result["status_code"] == "FINISHED"


def test_get_container_status_strips_creation_id(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        assert kwargs["endpoint"] == "/container_123"
        return {"id": "container_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    client.get_container_status("  container_123  ")


def test_get_container_status_rejects_invalid_id_type():
    client = create_test_client()

    invalid_ids = [123, None, True, 5.5]

    for creation_id in invalid_ids:
        try:
            client.get_container_status(creation_id)
            assert False, f"Expected ValueError for {creation_id!r}"
        except ValueError as exc:
            assert str(exc) == "Creation ID must be a string."


def test_get_container_status_rejects_empty_id():
    client = create_test_client()

    invalid_ids = ["", "   "]

    for creation_id in invalid_ids:
        try:
            client.get_container_status(creation_id)
            assert False, "Expected ValueError for empty ID"
        except ValueError as exc:
            assert str(exc) == "Creation ID cannot be empty."
            


def test_publish_media_rejects_invalid_creation_id_type():
    client = create_test_client()

    invalid_ids = [123, None, True, 5.5]

    for creation_id in invalid_ids:
        result = client.publish_media(creation_id)

        assert result["success"] is False
        assert result["error"] == (
            "Creation ID must be a string."
        )


def test_publish_media_strips_creation_id(monkeypatch):
    client = create_test_client()
    client.instagram_user_id = "test_user_id"

    def mock_status(creation_id):
        assert creation_id == "container_123"
        return {"status_code": "FINISHED"}

    def mock_request(**kwargs):
        assert kwargs["data"]["creation_id"] == "container_123"
        return {"id": "published_media_123"}

    monkeypatch.setattr(client, "get_container_status", mock_status)
    monkeypatch.setattr(client, "_request", mock_request)

    result = client.publish_media("  container_123  ")

    assert result["success"] is True


def test_publish_media_does_not_publish_unfinished_container(
    monkeypatch
):
    client = create_test_client()

    monkeypatch.setattr(
        client,
        "get_container_status",
        lambda creation_id: {"status_code": "IN_PROGRESS"}
    )

    def mock_request(**kwargs):
        raise AssertionError(
            "Publishing request should not be called."
        )

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.publish_media("container_123")

    assert result["success"] is False
    assert result["current_status"] == "IN_PROGRESS"
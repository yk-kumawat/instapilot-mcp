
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

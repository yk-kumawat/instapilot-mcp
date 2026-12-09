
import pytest

from instapilot.instagram.client import (
    CommentsClient,
    InstagramAPIError
)


def create_test_client():
    client = CommentsClient.__new__(CommentsClient)
    client.instagram_user_id = "test_user_id"
    return client


def test_get_media_comments(monkeypatch):
    client = create_test_client()

    expected_comments = [
        {
            "id": "comment_1",
            "text": "Amazing!",
            "username": "user_1"
        }
    ]

    def mock_request(**kwargs):
        return {"data": expected_comments}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.get_media_comments("media_123")

    assert result == expected_comments


def test_get_media_comments_rejects_empty_id():
    client = create_test_client()

    with pytest.raises(ValueError, match="Media ID cannot be empty"):
        client.get_media_comments("")


def test_get_media_comments_rejects_invalid_limit():
    client = create_test_client()

    with pytest.raises(ValueError, match="Limit must be between 1 and 100"):
        client.get_media_comments("media_123", limit=101)


def test_get_unanswered_comments(monkeypatch):
    client = create_test_client()

    def mock_request(method, endpoint, params=None, data=None):
        if endpoint == "/test_user_id":
            return {"username": "my_account"}

        if endpoint == "/media_123/comments":
            return {
                "data": [
                    {"id": "comment_1", "text": "First comment"},
                    {"id": "comment_2", "text": "Second comment"}
                ]
            }

        if endpoint == "/comment_1/replies":
            return {
                "data": [
                    {
                        "id": "reply_1",
                        "from": {"username": "my_account"}
                    }
                ]
            }

        if endpoint == "/comment_2/replies":
            return {"data": []}

        return {"data": []}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.get_unanswered_comments("media_123")

    assert len(result) == 1
    assert result[0]["id"] == "comment_2"


def test_get_unanswered_comments_requires_username(monkeypatch):
    client = create_test_client()

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: {"username": ""}
    )

    with pytest.raises(
        InstagramAPIError,
        match="Could not identify the connected Instagram account"
    ):
        client.get_unanswered_comments("media_123")


def test_reply_to_comment(monkeypatch):
    client = create_test_client()

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: {"id": "reply_123"}
    )

    result = client.reply_to_comment(
        "comment_123",
        "  Thank you!  "
    )

    assert result["success"] is True
    assert result["comment_id"] == "comment_123"
    assert result["reply"] == "Thank you!"
    assert result["response"]["id"] == "reply_123"


def test_reply_to_comment_rejects_empty_message():
    client = create_test_client()

    with pytest.raises(ValueError, match="Reply message cannot be empty"):
        client.reply_to_comment("comment_123", "   ")


def test_analyze_media_comments(monkeypatch):
    client = create_test_client()

    comments = [
        {"id": "comment_1"},
        {"id": "comment_2"},
        {"id": "comment_3"}
    ]

    unanswered = [
        {"id": "comment_2"}
    ]

    monkeypatch.setattr(
        client,
        "get_media_comments",
        lambda **kwargs: comments
    )

    monkeypatch.setattr(
        client,
        "get_unanswered_comments",
        lambda **kwargs: unanswered
    )

    result = client.analyze_media_comments("media_123")

    assert result["media_id"] == "media_123"
    assert result["total_comments"] == 3
    assert result["answered_comments"] == 2
    assert result["unanswered_comments"] == 1
    assert result["unanswered"] == unanswered

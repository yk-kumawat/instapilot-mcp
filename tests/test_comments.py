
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
        "_find_unanswered_comments",
        lambda comments: unanswered
    )

    result = client.analyze_media_comments("media_123")

    assert result["media_id"] == "media_123"
    assert result["total_comments"] == 3
    assert result["answered_comments"] == 2
    assert result["unanswered_comments"] == 1
    assert result["unanswered"] == unanswered

@pytest.mark.parametrize(
    "media_id",
    [123, None, True, 5.5]
)
def test_get_media_comments_rejects_invalid_id_types(media_id):
    client = create_test_client()

    with pytest.raises(ValueError, match="Media ID must be a string"):
        client.get_media_comments(media_id)
        
@pytest.mark.parametrize(
    "limit",
    [0, -1, 101, 1.5, "10", True, False, None]
)
def test_get_media_comments_rejects_invalid_limits(limit):
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Limit must be between 1 and 100"
    ):
        client.get_media_comments("media_123", limit=limit)

@pytest.mark.parametrize(
    "media_id",
    [123, None, True, 5.5]
)
def test_get_unanswered_comments_rejects_invalid_id_types(media_id):
    client = create_test_client()

    with pytest.raises(ValueError, match="Media ID must be a string"):
        client.get_unanswered_comments(media_id)

@pytest.mark.parametrize(
    "limit",
    [0, -1, 101, 1.5, "10", True, False, None]
)
def test_get_unanswered_comments_rejects_invalid_limits(limit):
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Limit must be between 1 and 100"
    ):
        client.get_unanswered_comments("media_123", limit=limit)
        
        
@pytest.mark.parametrize(
    "comment_id",
    [123, None, True, 5.5]
)
def test_reply_to_comment_rejects_invalid_id_types(comment_id):
    client = create_test_client()

    with pytest.raises(ValueError, match="Comment ID must be a string"):
        client.reply_to_comment(comment_id, "Thank you!")


@pytest.mark.parametrize(
    "message",
    [123, None, True, 5.5]
)
def test_reply_to_comment_rejects_invalid_message_types(message):
    client = create_test_client()

    with pytest.raises(ValueError, match="Reply message must be a string"):
        client.reply_to_comment("comment_123", message)


def test_reply_to_comment_rejects_empty_comment_id():
    client = create_test_client()

    with pytest.raises(ValueError, match="Comment ID cannot be empty"):
        client.reply_to_comment("   ", "Thank you!")

@pytest.mark.parametrize(
    "method_name",
    ["get_media_comments", "get_unanswered_comments"]
)
def test_comment_methods_reject_whitespace_media_id(method_name):
    client = create_test_client()

    method = getattr(client, method_name)

    with pytest.raises(ValueError, match="Media ID cannot be empty"):
        method("   ")


def test_get_media_comments_strips_media_id(monkeypatch):
    client = create_test_client()
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)
        return {"data": []}

    monkeypatch.setattr(client, "_request", mock_request)

    client.get_media_comments("  media_123  ")

    assert captured["endpoint"] == "/media_123/comments"


def test_reply_to_comment_strips_comment_id(monkeypatch):
    client = create_test_client()
    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)
        return {"id": "reply_123"}

    monkeypatch.setattr(client, "_request", mock_request)

    result = client.reply_to_comment(
        "  comment_123  ",
        "  Thank you!  "
    )

    assert captured["endpoint"] == "/comment_123/replies"
    assert captured["data"]["message"] == "Thank you!"
    assert result["comment_id"] == "comment_123"


def test_analyze_media_comments_fetches_comments_once(monkeypatch):
    client = create_test_client()

    call_count = {"count": 0}

    def mock_get_comments(**kwargs):
        call_count["count"] += 1
        return [
            {"id": "comment_1"},
            {"id": "comment_2"}
        ]

    monkeypatch.setattr(
        client,
        "get_media_comments",
        mock_get_comments
    )

    monkeypatch.setattr(
        client,
        "_find_unanswered_comments",
        lambda comments: [comments[1]]
    )

    result = client.analyze_media_comments("media_123")

    assert call_count["count"] == 1
    assert result["total_comments"] == 2
    assert result["answered_comments"] == 1
    assert result["unanswered_comments"] == 1
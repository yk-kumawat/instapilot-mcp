
import pytest

from instapilot.instagram.client import AccountClient


def create_test_client():
    client = AccountClient.__new__(AccountClient)
    client.instagram_user_id = "test_user_id"
    return client


def test_get_profile(monkeypatch):
    client = create_test_client()

    expected_profile = {
        "id": "test_user_id",
        "username": "test_account",
        "media_count": 25
    }

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: expected_profile
    )

    result = client.get_profile()

    assert result == expected_profile
    assert result["username"] == "test_account"
    assert result["media_count"] == 25


def test_get_recent_media(monkeypatch):
    client = create_test_client()

    expected_media = [
        {
            "id": "media_1",
            "caption": "First post",
            "media_type": "IMAGE"
        },
        {
            "id": "media_2",
            "caption": "Second post",
            "media_type": "VIDEO"
        }
    ]

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: {"data": expected_media}
    )

    result = client.get_recent_media()

    assert result == expected_media
    assert len(result) == 2


def test_get_recent_media_with_custom_limit(monkeypatch):
    client = create_test_client()

    captured = {}

    def mock_request(**kwargs):
        captured.update(kwargs)
        return {"data": []}

    monkeypatch.setattr(client, "_request", mock_request)

    client.get_recent_media(limit=10)

    assert captured["params"]["limit"] == 10


def test_get_recent_media_rejects_invalid_limit():
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Limit must be an integer between 1 and 100"
    ):
        client.get_recent_media(limit=101)



@pytest.mark.parametrize(
    "invalid_limit",
    [0, -1, 101, 1.5, "10", True, False, None]
)
def test_get_recent_media_rejects_invalid_limits(invalid_limit):
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Limit must be an integer between 1 and 100"
    ):
        client.get_recent_media(limit=invalid_limit)

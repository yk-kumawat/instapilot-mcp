import pytest
import httpx

from instapilot.scheduling.client import (
    SchedulingClient,
    SchedulingAPIError
)


def test_invalid_base_url():
    with pytest.raises(ValueError):
        SchedulingClient("invalid-url", "test-secret")


def test_empty_base_url():
    with pytest.raises(ValueError):
        SchedulingClient("", "test-secret")


def test_get_scheduled_posts(monkeypatch):

    def mock_request(**kwargs):
        return httpx.Response(
            200,
            json={
                "success": True,
                "count": 0,
                "posts": []
            }
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    client = SchedulingClient(
        "http://127.0.0.1:8787",
        "test-secret"
    )

    result = client.get_scheduled_posts()

    assert result["success"] is True
    assert result["count"] == 0
    assert result["posts"] == []


def test_api_error(monkeypatch):

    def mock_request(**kwargs):
        return httpx.Response(
            400,
            json={
                "success": False,
                "error": "Invalid request"
            }
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    client = SchedulingClient(
        "http://127.0.0.1:8787",
        "test-secret"
    )

    with pytest.raises(SchedulingAPIError):
        client.get_scheduled_posts()


def test_authentication_header_sent(monkeypatch):

    captured_headers = {}

    def mock_request(**kwargs):
        captured_headers.update(kwargs.get("headers", {}))

        return httpx.Response(
            200,
            json={
                "success": True,
                "count": 0,
                "posts": []
            }
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    client = SchedulingClient(
        "http://127.0.0.1:8787",
        "test-secret"
    )

    client.get_scheduled_posts()

    assert captured_headers["Authorization"] == "Bearer test-secret"
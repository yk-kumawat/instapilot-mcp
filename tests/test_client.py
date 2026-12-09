
import httpx
import pytest

from instapilot.instagram.client.client import (
    InstagramClient,
    InstagramAPIError
)


def create_test_client():
    client = InstagramClient.__new__(InstagramClient)

    client.access_token = "test_token"
    client.instagram_user_id = "test_user_id"
    client.base_url = "https://graph.facebook.com/v27.0"

    client.headers = {
        "Authorization": "Bearer test_token"
    }

    return client


def test_request_success(monkeypatch):
    client = create_test_client()

    expected_response = {
        "id": "123",
        "username": "test_account"
    }

    def mock_request(**kwargs):
        return httpx.Response(
            200,
            json=expected_response
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    result = client._request(
        method="GET",
        endpoint="/123"
    )

    assert result == expected_response


def test_request_meta_api_error(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        return httpx.Response(
            400,
            json={
                "error": {
                    "message": "Invalid request"
                }
            }
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    with pytest.raises(
        InstagramAPIError,
        match="Invalid request"
    ):
        client._request(
            method="GET",
            endpoint="/123"
        )


def test_request_network_error(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        raise httpx.ConnectError("Connection failed")

    monkeypatch.setattr(httpx, "request", mock_request)

    with pytest.raises(
        InstagramAPIError,
        match="Could not connect to Meta API"
    ):
        client._request(
            method="GET",
            endpoint="/123"
        )


def test_request_timeout(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(httpx, "request", mock_request)

    with pytest.raises(
        InstagramAPIError,
        match="Meta API request timed out"
    ):
        client._request(
            method="GET",
            endpoint="/123"
        )


def test_request_invalid_json(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        return httpx.Response(
            200,
            content=b"Invalid JSON"
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    with pytest.raises(
        InstagramAPIError,
        match="invalid JSON response"
    ):
        client._request(
            method="GET",
            endpoint="/123"
        )


def test_request_unexpected_response_format(monkeypatch):
    client = create_test_client()

    def mock_request(**kwargs):
        return httpx.Response(
            200,
            json=["unexpected", "response"]
        )

    monkeypatch.setattr(httpx, "request", mock_request)

    with pytest.raises(
        InstagramAPIError,
        match="unexpected response format"
    ):
        client._request(
            method="GET",
            endpoint="/123"
        )

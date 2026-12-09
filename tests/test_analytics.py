
import pytest

from instapilot.instagram.client import AnalyticsClient


def create_test_client():
    client = AnalyticsClient.__new__(AnalyticsClient)
    client.instagram_user_id = "test_user_id"
    return client


def test_get_account_insights(monkeypatch):
    client = create_test_client()

    expected_data = [
        {"name": "reach", "total_value": {"value": 500}},
        {"name": "views", "total_value": {"value": 1200}}
    ]

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: {"data": expected_data}
    )

    result = client.get_account_insights()

    assert result == expected_data


def test_get_media_insights(monkeypatch):
    client = create_test_client()

    expected_data = [
        {"name": "reach", "values": [{"value": 200}]},
        {"name": "views", "values": [{"value": 600}]}
    ]

    monkeypatch.setattr(
        client,
        "_request",
        lambda **kwargs: {"data": expected_data}
    )

    result = client.get_media_insights("media_123")

    assert result == expected_data


def test_get_media_insights_rejects_empty_id():
    client = create_test_client()

    with pytest.raises(ValueError, match="Media ID cannot be empty"):
        client.get_media_insights("")


def test_compare_media_performance():
    client = create_test_client()

    mock_data = {
        "media_1": [
            {"name": "reach", "values": [{"value": 200}]},
            {"name": "views", "values": [{"value": 500}]},
            {"name": "total_interactions", "values": [{"value": 40}]}
        ],
        "media_2": [
            {"name": "reach", "values": [{"value": 300}]},
            {"name": "views", "values": [{"value": 900}]},
            {"name": "total_interactions", "values": [{"value": 75}]}
        ]
    }

    client.get_media_insights = lambda media_id: mock_data[media_id]

    result = client.compare_media_performance(
        ["media_1", "media_2"]
    )

    assert len(result["posts"]) == 2

    assert result["summary"]["best_reach"] == {
        "media_id": "media_2",
        "value": 300
    }

    assert result["summary"]["most_views"] == {
        "media_id": "media_2",
        "value": 900
    }

    assert result["summary"]["most_interactions"] == {
        "media_id": "media_2",
        "value": 75
    }


def test_compare_media_calculates_engagement_rate():
    client = create_test_client()

    client.get_media_insights = lambda media_id: [
        {"name": "reach", "values": [{"value": 200}]},
        {"name": "total_interactions", "values": [{"value": 50}]}
    ]

    result = client.compare_media_performance(
        ["media_1", "media_2"]
    )

    assert result["posts"][0][
        "engagement_rate_by_reach_percent"
    ] == 25.0


def test_compare_media_assigns_interaction_rank():
    client = create_test_client()

    mock_data = {
        "media_1": [
            {"name": "total_interactions", "values": [{"value": 20}]}
        ],
        "media_2": [
            {"name": "total_interactions", "values": [{"value": 80}]}
        ]
    }

    client.get_media_insights = lambda media_id: mock_data[media_id]

    result = client.compare_media_performance(
        ["media_1", "media_2"]
    )

    assert result["posts"][0]["media_id"] == "media_2"
    assert result["posts"][0]["interaction_rank"] == 1
    assert result["posts"][1]["interaction_rank"] == 2


def test_compare_media_rejects_invalid_number_of_ids():
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Provide between 2 and 5 media IDs"
    ):
        client.compare_media_performance(["media_1"])


def test_compare_media_rejects_duplicate_ids():
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Duplicate media IDs are not allowed"
    ):
        client.compare_media_performance(
            ["media_1", "media_1"]
        )



@pytest.mark.parametrize(
    "invalid_media_id",
    [123, None, True, 5.5]
)
def test_get_media_insights_rejects_invalid_id_types(
    invalid_media_id
):
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Media ID must be a string"
    ):
        client.get_media_insights(invalid_media_id)


@pytest.mark.parametrize(
    "invalid_media_ids",
    [
        "media1,media2",
        None,
        123,
        ["media1"],
        ["media1", "media2", "media3",
         "media4", "media5", "media6"]
    ]
)
def test_compare_media_rejects_invalid_inputs(
    invalid_media_ids
):
    client = create_test_client()

    with pytest.raises(ValueError):
        client.compare_media_performance(invalid_media_ids)


@pytest.mark.parametrize(
    "invalid_media_ids",
    [
        ["media1", ""],
        ["media1", "   "],
        ["media1", 123],
        ["media1", None],
        ["media1", True]
    ]
)
def test_compare_media_rejects_invalid_media_ids(
    invalid_media_ids
):
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Each media ID must be a non-empty string"
    ):
        client.compare_media_performance(invalid_media_ids)


def test_compare_media_rejects_duplicates_after_trimming():
    client = create_test_client()

    with pytest.raises(
        ValueError,
        match="Duplicate media IDs"
    ):
        client.compare_media_performance(
            ["media1", " media1 "]
        )

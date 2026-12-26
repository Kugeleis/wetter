from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

from utilities.providers.tomorrow_io import APIKeyError, TomorrowIOProvider


@pytest.fixture
def valid_api_key():
    return "test_tomorrow_io_api_key"


@pytest.fixture
def tomorrow_io_provider(valid_api_key):
    return TomorrowIOProvider(api_key=valid_api_key)


@pytest.fixture
def mock_successful_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "data": {
            "timelines": [
                {
                    "timestep": "1h",
                    "intervals": [
                        {
                            "startTime": "2023-01-01T00:00:00Z",
                            "values": {
                                "temperature": 5.0,
                                "humidity": 80,
                                "windSpeed": 5.0,
                                "precipitationIntensity": 0.0,
                            },
                        },
                        {
                            "startTime": "2023-01-01T01:00:00Z",
                            "values": {
                                "temperature": 4.5,
                                "humidity": 82,
                                "windSpeed": 5.5,
                                "precipitationIntensity": 0.1,
                            },
                        },
                    ],
                }
            ]
        }
    }
    return mock_resp


@pytest.fixture
def mock_api_error_response():
    mock_resp = Mock()
    mock_resp.status_code = 400
    mock_resp.json.return_value = {"code": 400, "message": "API key invalid"}
    return mock_resp


def test_init_valid_api_key(valid_api_key):
    provider = TomorrowIOProvider(api_key=valid_api_key)
    assert provider.api_key == valid_api_key


def test_init_invalid_api_key():
    with pytest.raises(APIKeyError, match="Valid Tomorrow.io API key is required"):
        TomorrowIOProvider(api_key="")
    with pytest.raises(APIKeyError, match="Valid Tomorrow.io API key is required"):
        TomorrowIOProvider(api_key="your_api_key")


@patch("requests.post")
def test_fetch_weather_data_success(
    mock_post, tomorrow_io_provider, mock_successful_response
):
    mock_post.return_value = mock_successful_response
    data = tomorrow_io_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date="2023-01-01",
        end_date="2023-01-01",
        hourly_params=["temperature_2m", "relative_humidity_2m"],
    )
    mock_post.assert_called_once()
    assert "data" in data
    assert "timelines" in data["data"]


@patch(
    "requests.post", side_effect=requests.exceptions.RequestException("Network error")
)
def test_fetch_weather_data_network_error(mock_post, tomorrow_io_provider):
    with pytest.raises(
        requests.exceptions.RequestException, match="Tomorrow.io API request error"
    ):
        tomorrow_io_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


@patch("requests.post")
def test_fetch_weather_data_api_error(
    mock_post, tomorrow_io_provider, mock_api_error_response
):
    mock_post.return_value = mock_api_error_response
    with pytest.raises(ValueError, match="Tomorrow.io API Error: API key invalid"):
        tomorrow_io_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


def test_process_weather_data_success(tomorrow_io_provider, mock_successful_response):
    raw_data = mock_successful_response.json()
    df = tomorrow_io_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "wind_speed_10m" in df.columns
    assert "precipitation" in df.columns
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["time"])


def test_process_weather_data_missing_timeline_key(tomorrow_io_provider):
    raw_data = {"data": {}}
    with pytest.raises(KeyError, match="No timeline data found in response"):
        tomorrow_io_provider.process_weather_data(raw_data, [])


def test_process_weather_data_missing_intervals_key(tomorrow_io_provider):
    raw_data = {"data": {"timelines": [{"timestep": "1h"}]}}
    with pytest.raises(
        KeyError, match="Missing expected key in Tomorrow.io response: 'intervals'"
    ):
        tomorrow_io_provider.process_weather_data(raw_data, [])

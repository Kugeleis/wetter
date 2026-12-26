from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

from utilities.providers.openweathermap import APIKeyError, OpenWeatherMapProvider


@pytest.fixture
def valid_api_key():
    return "test_api_key"


@pytest.fixture
def openweathermap_provider(valid_api_key):
    return OpenWeatherMapProvider(api_key=valid_api_key)


@pytest.fixture
def mock_forecast_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "cod": "200",
        "message": 0,
        "cnt": 2,
        "list": [
            {
                "dt": 1672531200,  # 2023-01-01 00:00:00 UTC
                "main": {"temp": 10.0, "humidity": 80},
                "wind": {"speed": 5.0},
                "rain": {"1h": 0.5},
            },
            {
                "dt": 1672542000,  # 2023-01-01 03:00:00 UTC
                "main": {"temp": 10.5, "humidity": 82},
                "wind": {"speed": 5.5},
                "rain": {"1h": 0.1},
            },
        ],
    }
    return mock_resp


@pytest.fixture
def mock_historical_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "lat": 0,
        "lon": 0,
        "timezone": "UTC",
        "timezone_offset": 0,
        "current": {},
        "hourly": [],
        "daily": [],
        "data": [
            {
                "dt": 1672531200,  # 2023-01-01 00:00:00 UTC
                "temp": 8.0,
                "humidity": 75,
                "wind_speed": 4.0,
                "rain": {"1h": 0.2},
            }
        ],
    }
    return mock_resp


def test_init_valid_api_key(valid_api_key):
    provider = OpenWeatherMapProvider(api_key=valid_api_key)
    assert provider.api_key == valid_api_key


def test_init_invalid_api_key():
    with pytest.raises(APIKeyError, match="Valid OpenWeatherMap API key is required"):
        OpenWeatherMapProvider(api_key="")
    with pytest.raises(APIKeyError, match="Valid OpenWeatherMap API key is required"):
        OpenWeatherMapProvider(api_key="your_api_key")


@patch("requests.get")
def test_fetch_weather_data_forecast(
    mock_get, openweathermap_provider, mock_forecast_response
):
    mock_get.return_value = mock_forecast_response
    # Set date to be in the future relative to now
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    data = openweathermap_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date=future_date,
        end_date=future_date,
        hourly_params=[],
    )
    mock_get.assert_called_once_with(
        openweathermap_provider.current_url,
        params=mock_get.call_args[1]["params"],
        timeout=30,
    )
    assert "list" in data


@patch("requests.get")
def test_fetch_weather_data_historical(
    mock_get, openweathermap_provider, mock_historical_response
):
    mock_get.return_value = mock_historical_response
    # Set date to be in the past relative to now
    past_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    data = openweathermap_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date=past_date,
        end_date=past_date,
        hourly_params=[],
    )
    mock_get.assert_called_once_with(
        openweathermap_provider.historical_url,
        params=mock_get.call_args[1]["params"],
        timeout=30,
    )
    assert "list" in data


@patch(
    "requests.get", side_effect=requests.exceptions.RequestException("Network error")
)
def test_fetch_weather_data_network_error(mock_get, openweathermap_provider):
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    with pytest.raises(
        requests.exceptions.RequestException, match="Network or API request error"
    ):
        openweathermap_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date=future_date,
            end_date=future_date,
            hourly_params=[],
        )


@patch("requests.get")
def test_fetch_weather_data_api_error(mock_get, openweathermap_provider):
    mock_resp = Mock()
    mock_resp.status_code = 401
    mock_resp.json.return_value = {"cod": "401", "message": "Invalid API key"}
    mock_get.return_value = mock_resp
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    with pytest.raises(ValueError, match="API Error: Invalid API key"):
        openweathermap_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date=future_date,
            end_date=future_date,
            hourly_params=[],
        )


def test_process_weather_data_forecast_success(
    openweathermap_provider, mock_forecast_response
):
    raw_data = mock_forecast_response.json()
    df = openweathermap_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "wind_speed_10m" in df.columns
    assert "precipitation" in df.columns
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["time"])


def test_process_weather_data_historical_success(
    openweathermap_provider, mock_historical_response
):
    raw_data = mock_historical_response.json()
    df = openweathermap_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "wind_speed_10m" in df.columns
    assert "precipitation" in df.columns
    assert len(df) == 1
    assert pd.api.types.is_datetime64_any_dtype(df["time"])


def test_process_weather_data_missing_key(openweathermap_provider):
    raw_data = {"invalid_key": []}
    with pytest.raises(KeyError, match=r"Missing expected key in API response: .*"):
        openweathermap_provider.process_weather_data(raw_data, [])

from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

from utilities.providers.weatherapi import APIKeyError, WeatherAPIProvider


@pytest.fixture
def valid_api_key():
    return "test_weatherapi_key"


@pytest.fixture
def weatherapi_provider(valid_api_key):
    return WeatherAPIProvider(api_key=valid_api_key)


@pytest.fixture
def mock_forecast_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "forecast": {
            "forecastday": [
                {
                    "date": "2023-01-01",
                    "hour": [
                        {
                            "time": "2023-01-01 00:00",
                            "temp_c": 10.0,
                            "humidity": 80,
                            "wind_kph": 18.0,
                            "precip_mm": 0.0,
                        },
                        {
                            "time": "2023-01-01 01:00",
                            "temp_c": 9.5,
                            "humidity": 82,
                            "wind_kph": 20.0,
                            "precip_mm": 0.1,
                        },
                    ],
                }
            ]
        }
    }
    return mock_resp


@pytest.fixture
def mock_historical_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "forecast": {
            "forecastday": [
                {
                    "date": "2022-12-31",
                    "hour": [
                        {
                            "time": "2022-12-31 00:00",
                            "temp_c": 5.0,
                            "humidity": 70,
                            "wind_kph": 10.0,
                            "precip_mm": 0.5,
                        }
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
    mock_resp.json.return_value = {
        "error": {"code": 1006, "message": "API key not provided."}
    }
    return mock_resp


def test_init_valid_api_key(valid_api_key):
    provider = WeatherAPIProvider(api_key=valid_api_key)
    assert provider.api_key == valid_api_key


def test_init_invalid_api_key():
    with pytest.raises(APIKeyError, match="Valid WeatherAPI.com API key is required"):
        WeatherAPIProvider(api_key="")
    with pytest.raises(APIKeyError, match="Valid WeatherAPI.com API key is required"):
        WeatherAPIProvider(api_key="your_api_key")


@patch("requests.get")
def test_fetch_weather_data_forecast(
    mock_get, weatherapi_provider, mock_forecast_response
):
    mock_get.return_value = mock_forecast_response
    # Set date to be in the future relative to now
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    data = weatherapi_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date=future_date,
        end_date=future_date,
        hourly_params=[],
    )
    mock_get.assert_called_once_with(
        f"{weatherapi_provider.base_url}/forecast.json",
        params=mock_get.call_args[1]["params"],
        timeout=30,
    )
    assert "forecast" in data


@patch("requests.get")
def test_fetch_weather_data_historical(
    mock_get, weatherapi_provider, mock_historical_response
):
    mock_get.return_value = mock_historical_response
    # Set date to be in the past relative to now
    past_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    data = weatherapi_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date=past_date,
        end_date=past_date,
        hourly_params=[],
    )
    mock_get.assert_called_once_with(
        f"{weatherapi_provider.base_url}/history.json",
        params=mock_get.call_args[1]["params"],
        timeout=30,
    )
    assert "forecast" in data


@patch(
    "requests.get", side_effect=requests.exceptions.RequestException("Network error")
)
def test_fetch_weather_data_network_error(mock_get, weatherapi_provider):
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    with pytest.raises(
        requests.exceptions.RequestException, match="WeatherAPI request error"
    ):
        weatherapi_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date=future_date,
            end_date=future_date,
            hourly_params=[],
        )


@patch("requests.get")
def test_fetch_weather_data_api_error(
    mock_get, weatherapi_provider, mock_api_error_response
):
    mock_get.return_value = mock_api_error_response
    future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    with pytest.raises(ValueError, match="WeatherAPI Error: API key not provided."):
        weatherapi_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date=future_date,
            end_date=future_date,
            hourly_params=[],
        )


def test_process_weather_data_success(weatherapi_provider, mock_forecast_response):
    raw_data = mock_forecast_response.json()
    df = weatherapi_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert "wind_speed_10m" in df.columns
    assert "precipitation" in df.columns
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["time"])


def test_process_weather_data_missing_key(weatherapi_provider):
    raw_data = {"invalid_key": []}
    with pytest.raises(KeyError, match="Missing expected key in WeatherAPI response"):
        weatherapi_provider.process_weather_data(raw_data, [])

import pytest
import requests
import pandas as pd
from unittest.mock import patch, Mock
from utilities.providers.open_meteo import OpenMeteoWeatherDataProvider

@pytest.fixture
def open_meteo_provider():
    return OpenMeteoWeatherDataProvider()

@pytest.fixture
def mock_successful_response():
    mock_resp = Mock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "latitude": 52.52,
        "longitude": 13.41,
        "generationtime_ms": 0.123,
        "utc_offset_seconds": 0,
        "timezone": "Europe/Berlin",
        "timezone_abbreviation": "CEST",
        "elevation": 38.0,
        "hourly_units": {
            "time": "iso8601",
            "temperature_2m": "°C",
            "relative_humidity_2m": "%"
        },
        "hourly": {
            "time": [
                "2023-01-01T00:00",
                "2023-01-01T01:00"
            ],
            "temperature_2m": [
                5.0,
                4.5
            ],
            "relative_humidity_2m": [
                80.0,
                82.0
            ]
        }
    }
    return mock_resp

@pytest.fixture
def mock_api_error_response():
    mock_resp = Mock()
    mock_resp.status_code = 400
    mock_resp.json.return_value = {"error": True, "reason": "Invalid parameters"}
    return mock_resp

def test_fetch_weather_data_success(open_meteo_provider, mock_successful_response):
    with patch('requests.get', return_value=mock_successful_response) as mock_get:
        data = open_meteo_provider.fetch_weather_data(
            latitude=52.52,
            longitude=13.41,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=["temperature_2m", "relative_humidity_2m"]
        )
        mock_get.assert_called_once()
        assert "hourly" in data
        assert len(data["hourly"]["time"]) == 2

def test_fetch_weather_data_network_error(open_meteo_provider):
    with patch('requests.get', side_effect=requests.exceptions.RequestException("Network error")):
        with pytest.raises(requests.exceptions.RequestException, match="Network or API request error"):
            open_meteo_provider.fetch_weather_data(
                latitude=52.52,
                longitude=13.41,
                start_date="2023-01-01",
                end_date="2023-01-01",
                hourly_params=["temperature_2m"]
            )

def test_fetch_weather_data_api_error(open_meteo_provider, mock_api_error_response):
    with patch('requests.get', return_value=mock_api_error_response):
        with pytest.raises(ValueError, match="API Error: Invalid parameters"):
            open_meteo_provider.fetch_weather_data(
                latitude=52.52,
                longitude=13.41,
                start_date="2023-01-01",
                end_date="2023-01-01",
                hourly_params=["temperature_2m"]
            )

def test_process_weather_data_success(open_meteo_provider, mock_successful_response):
    raw_data = mock_successful_response.json()
    df = open_meteo_provider.process_weather_data(raw_data, ["temperature_2m", "relative_humidity_2m"])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert "relative_humidity_2m" in df.columns
    assert pd.api.types.is_datetime64_any_dtype(df['time'])
    assert len(df) == 2

def test_process_weather_data_missing_hourly_key(open_meteo_provider):
    raw_data = {"some_other_key": {}}
    with pytest.raises(KeyError, match="Missing expected key in API response: 'hourly'"):
        open_meteo_provider.process_weather_data(raw_data, ["temperature_2m"])

def test_process_weather_data_empty_raw_data(open_meteo_provider):
    raw_data = {}
    with pytest.raises(KeyError, match="Missing expected key in API response: 'hourly'"):
        open_meteo_provider.process_weather_data(raw_data, ["temperature_2m"])

from unittest.mock import AsyncMock, Mock, patch

import pandas as pd
import pytest

from utilities.providers.python_weather import PythonWeatherProvider


@pytest.fixture
def python_weather_provider():
    return PythonWeatherProvider()


@pytest.fixture
def mock_python_weather_client():
    mock_weather = Mock()
    mock_weather.temperature = 15.0
    mock_weather.description = "Clear"
    mock_weather.humidity = 70
    mock_weather.wind_speed = 10.0
    mock_weather.pressure = 1012.0

    mock_hourly_forecast = Mock()
    mock_hourly_forecast.time = "2023-01-01T00:00:00Z"
    mock_hourly_forecast.temperature = 14.0
    mock_hourly_forecast.description = "Partly Cloudy"
    mock_hourly_forecast.humidity = 75
    mock_hourly_forecast.wind_speed = 8.0
    mock_hourly_forecast.precipitation = 0.0

    mock_daily_forecast = Mock()
    mock_daily_forecast.date = "2023-01-01"
    mock_daily_forecast.temperature = 12.0
    mock_daily_forecast.description = "Cloudy"
    mock_daily_forecast.hourly = [mock_hourly_forecast]

    mock_weather.forecasts = [mock_daily_forecast]

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_weather
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None
    return mock_client


@patch("utilities.providers.python_weather.PythonWeatherProvider._get_weather_async")
@patch("asyncio.run")
def test_fetch_weather_data_success(
    mock_asyncio_run,
    mock_get_weather_async,
    python_weather_provider,
    mock_python_weather_client,
):
    # Mock the async method return value properly
    mock_get_weather_async.return_value = mock_python_weather_client
    mock_asyncio_run.return_value = mock_python_weather_client

    # Set up the mock weather object with proper attributes
    mock_python_weather_client.temperature = 15.0
    mock_python_weather_client.description = "Sunny"

    data = python_weather_provider.fetch_weather_data(
        latitude=0,
        longitude=0,
        start_date="2023-01-01",
        end_date="2023-01-01",
        hourly_params=[],
    )
    mock_asyncio_run.assert_called_once()
    assert "current" in data
    assert "forecasts" in data
    assert data["current"]["temperature"] == 15.0


@patch.dict("sys.modules", {"python_weather": None})
def test_fetch_weather_data_import_error(python_weather_provider):
    with pytest.raises(ImportError, match="python-weather package is required"):
        python_weather_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


@patch("asyncio.run", side_effect=Exception("Async error"))
def test_fetch_weather_data_general_error(mock_asyncio_run, python_weather_provider):
    with pytest.raises(ValueError, match="python-weather error: Async error"):
        python_weather_provider.fetch_weather_data(
            latitude=0,
            longitude=0,
            start_date="2023-01-01",
            end_date="2023-01-01",
            hourly_params=[],
        )


def test_process_weather_data_success_with_hourly(python_weather_provider):
    raw_data = {
        "current": {"temperature": 15.0},
        "forecasts": [
            {
                "date": "2023-01-01",
                "hourly": [
                    {
                        "time": "2023-01-01T00:00:00Z",
                        "temperature": 14.0,
                        "humidity": 75,
                        "wind_speed": 8.0,
                        "precipitation": 0.0,
                    }
                ],
            }
        ],
    }
    df = python_weather_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert len(df) == 1
    assert df["temperature_2m"].iloc[0] == 14.0


def test_process_weather_data_success_no_hourly(python_weather_provider):
    raw_data = {
        "current": {"temperature": 15.0},
        "forecasts": [{"date": "2023-01-01", "temperature": 12.0}],
    }
    df = python_weather_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert len(df) == 1
    assert df["temperature_2m"].iloc[0] == 12.0


def test_process_weather_data_only_current(python_weather_provider):
    raw_data = {
        "current": {
            "temperature": 15.0,
            "humidity": 70,
            "wind_speed": 10.0,
            "pressure": 1012.0,
            "description": "Clear",
        }
    }
    df = python_weather_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns
    assert len(df) == 1
    assert df["temperature_2m"].iloc[0] == 15.0


def test_process_weather_data_empty_raw_data(python_weather_provider):
    raw_data = {}
    df = python_weather_provider.process_weather_data(raw_data, [])
    assert isinstance(df, pd.DataFrame)
    assert df.empty


def test_get_provider_info(python_weather_provider):
    info = python_weather_provider.get_provider_info()
    assert info["name"] == "python-weather"
    assert info["api_key_required"] is False
    assert "temperature_2m" in info["supported_parameters"]

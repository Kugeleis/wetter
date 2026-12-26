import pandas as pd
import pytest

from utilities.core import (
    APIKeyError,
    DateRangeError,
    LocationError,
    ParameterError,
    WeatherDataError,
    WeatherDataProvider,
)


# Mock implementation of WeatherDataProvider for testing abstract methods
class MockWeatherDataProvider(WeatherDataProvider):
    def fetch_weather_data(
        self, latitude, longitude, start_date, end_date, hourly_params
    ):
        if latitude == 0 and longitude == 0:
            raise LocationError("Invalid coordinates")
        if not start_date or not end_date:
            raise DateRangeError("Invalid date range")
        if "invalid_param" in hourly_params:
            raise ParameterError("Invalid parameter")
        return {"hourly": {"time": ["2024-01-01T00:00"], "temperature_2m": [10]}}

    def process_weather_data(self, raw_data, hourly_params):
        if not raw_data or "hourly" not in raw_data:
            raise KeyError("Missing hourly data")
        df = pd.DataFrame(raw_data["hourly"])
        df["time"] = pd.to_datetime(df["time"])
        return df


def test_weather_data_provider_abstract_methods():
    provider = MockWeatherDataProvider()

    # Test fetch_weather_data
    data = provider.fetch_weather_data(
        10.0, 20.0, "2024-01-01", "2024-01-02", ["temperature_2m"]
    )
    assert "hourly" in data
    assert "time" in data["hourly"]

    with pytest.raises(LocationError):
        provider.fetch_weather_data(
            0, 0, "2024-01-01", "2024-01-02", ["temperature_2m"]
        )

    with pytest.raises(DateRangeError):
        provider.fetch_weather_data(10.0, 20.0, "", "", ["temperature_2m"])

    with pytest.raises(ParameterError):
        provider.fetch_weather_data(
            10.0, 20.0, "2024-01-01", "2024-01-02", ["invalid_param"]
        )

    # Test process_weather_data
    df = provider.process_weather_data(
        {"hourly": {"time": ["2024-01-01T00:00"], "temperature_2m": [10]}},
        ["temperature_2m"],
    )
    assert isinstance(df, pd.DataFrame)
    assert "time" in df.columns
    assert "temperature_2m" in df.columns

    with pytest.raises(KeyError):
        provider.process_weather_data({}, ["temperature_2m"])


def test_custom_exceptions():
    with pytest.raises(WeatherDataError):
        raise WeatherDataError("Test WeatherDataError")

    with pytest.raises(APIKeyError):
        raise APIKeyError("Test APIKeyError")

    with pytest.raises(LocationError):
        raise LocationError("Test LocationError")

    with pytest.raises(DateRangeError):
        raise DateRangeError("Test DateRangeError")

    with pytest.raises(ParameterError):
        raise ParameterError("Test ParameterError")
